"""
Analytics app services — index calculator.

Calculates the AIRINDEX weighted price-relative index.

Index formula:
    I(t) = 100 × Σ [w(i) × P(i,t) / P(i,0)]

Where:
    I(t)   = index value at time t
    P(i,t) = current comparable price for route i at time t
    P(i,0) = base-period comparable price for route i
    w(i)   = route weight (all active weights should sum to 1)

Syllabus alignment: Project-specific (Phase 9 — Index Calculation).
"""

from decimal import Decimal, InvalidOperation, DivisionByZero
from django.db.models import Sum, F, DecimalField
from django.db.models.functions import Coalesce

from analytics.models import AirfareIndex, RouteIndex, IndexBase
from fares.models import FareObservation
from airports.models import Route


def calculate_index(index_base=None, recompute: bool = False):
    """
    Calculate the aggregate Airfare Index value for the given IndexBase.

    If index_base is None, uses the latest IndexBase.
    If recompute is True, recalculates even if index values already exist.

    Returns the AirfareIndex instance that was created/updated.

    The calculation steps:
        1. Resolve the IndexBase and base-period dates.
        2. Fetch all active routes with their weights.
        3. For each route, find the latest FareObservation at or before
           the base-period end date → P(i,0).
        4. For each route, find the latest FareObservation overall → P(i,t).
        5. Compute the price relative P(i,t) / P(i,0) for each route.
        6. Multiply by the route weight w(i).
        7. Sum all weighted price relatives and multiply by 100.
        8. Store the result in AirfareIndex.
        9. Calculate per-route RouteIndex values.
        10. Compute percentage_change from the previous AirfareIndex.
    """
    # ------------------------------------------------------------------
    # 1. Resolve IndexBase
    # ------------------------------------------------------------------
    if index_base is None:
        index_base = IndexBase.objects.order_by('-created_at').first()
    if index_base is None:
        raise ValueError('No IndexBase defined. Create one in Django Admin first.')

    base_start = index_base.base_period_start
    base_end = index_base.base_period_end

    # ------------------------------------------------------------------
    # 2. Fetch all active routes with weights
    # ------------------------------------------------------------------
    routes = Route.objects.filter(is_active=True).select_related('origin', 'destination')
    if not routes.exists():
        # No routes → create an index with value 0 and no percentage change
        AirfareIndex.objects.update_or_create(
            index_base=index_base,
            index_date=base_end,
            defaults={
                'index_value': Decimal('0'),
                'percentage_change': None,
                'routes_included': 0,
                'total_observations': 0,
            }
        )
        return None

    # ------------------------------------------------------------------
    # 3 & 4. Find P(i,0) and P(i,t) per route
    # ------------------------------------------------------------------
    # P(i,0): latest observation whose collected_at <= base_end
    # P(i,t): latest observation overall (most recent)

    # Build queryset of fare observations relevant to this index calculation
    # We'll use the route's weight as stored in the Route model.

    # Route i's weight: from the Route model
    # We'll annotate observations with weights and compute per-route.

    # Get all fare observations for these routes, filtered to the base period
    # and the latest overall.

    # We'll do this in Python for clarity, using the ORM to fetch needed data.
    from django.utils import timezone

    # --- P(i,0): latest observation at or before base_end per route ---
    # We'll annotate routes with their weight and then look up observations.

    # Collect per-route data: route_id → {weight, P0, Pt}
    route_data = {}

    for route in routes:
        weight = route.weight
        # P(i,0): latest observation collected at or before base_end
        # We need fare observations for this route where collected_at <= base_end
        # and we want the latest such observation.

        # Use the route's fare_observations reverse relation.
        # We filter by collected_at <= base_end and take the latest.
        p0_obs = (
            route.fare_observations
            .filter(collected_at__date__lte=base_end)
            .order_by('-collected_at')
            .first()
        )

        # P(i,t): latest observation overall (most recent by collected_at)
        pt_obs = (
            route.fare_observations
            .order_by('-collected_at')
            .first()
        )

        p0_price = Decimal('0')
        if p0_obs and p0_obs.price is not None:
            p0_price = Decimal(str(p0_obs.price))

        pt_price = Decimal('0')
        if pt_obs and pt_obs.price is not None:
            pt_price = Decimal(str(pt_obs.price))

        route_data[route.id] = {
            'weight': weight,
            'p0': p0_price,
            'pt': pt_price,
            'route': route,
        }

    # ------------------------------------------------------------------
    # 5 & 6 & 7. Compute weighted index value
    # ------------------------------------------------------------------
    total_weight = Decimal('0')
    weighted_sum = Decimal('0')

    for route_id, data in route_data.items():
        w = data['weight']
        p0 = data['p0']
        pt = data['pt']
        total_weight += w

        if p0 > 0:
            # price relative = pt / p0
            try:
                ratio = pt / p0
            except (InvalidOperation, DivisionByZero):
                ratio = Decimal('0')
            weighted_sum += w * ratio
        # if p0 == 0, we skip this route (cannot compute relative)

    # Avoid division by zero if total_weight is 0
    if total_weight == 0:
        index_value = Decimal('0')
    else:
        index_value = (weighted_sum / total_weight) * Decimal('100')

    # ------------------------------------------------------------------
    # 8. Store the aggregate AirfareIndex
    # ------------------------------------------------------------------
    from datetime import date as dt_date
    idx_date = base_end  # use base period end as the index date, or today

    # Check if we already have an index for this base on this date
    obj, created = AirfareIndex.objects.update_or_create(
        index_base=index_base,
        index_date=idx_date,
        defaults={
            'index_value': index_value,
            'percentage_change': None,  # will be set below
            'routes_included': len(route_data),
            'total_observations': sum(
                1 for d in route_data.values()
                if d['p0'] > 0 or d['pt'] > 0
            ),
        }
    )

    # ------------------------------------------------------------------
    # 9. Calculate per-route RouteIndex values
    # ------------------------------------------------------------------
    for route_id, data in route_data.items():
        route = data['route']
        w = data['weight']
        p0 = data['p0']
        pt = data['pt']

        if p0 > 0:
            route_index_value = (pt / p0) * Decimal('100')
        else:
            route_index_value = Decimal('0')

        # Check if a RouteIndex already exists for this route/index_base/date
        # The unique_together is (route, index_base, index_date)
        # We'll use the idx_date (base_end) as the index_date for the route index
        RouteIndex.objects.update_or_create(
            route=route,
            index_base=index_base,
            index_date=idx_date,
            defaults={
                'index_value': route_index_value,
                'observation_count': 1 if p0 > 0 or pt > 0 else 0,
                'avg_fare': (pt if pt > 0 else Decimal('0')),
            }
        )

    # ------------------------------------------------------------------
    # 10. Compute percentage_change from previous AirfareIndex
    # ------------------------------------------------------------------
    prev_index = (
        AirfareIndex.objects
        .filter(index_base=index_base)
        .exclude(pk=obj.pk)
        .order_by('-index_date')
        .first()
    )

    percentage_change = None
    if prev_index and obj.index_value is not None and prev_index.index_value > 0:
        try:
            percentage_change = ((obj.index_value - prev_index.index_value) / prev_index.index_value) * Decimal('100')
        except (InvalidOperation, DivisionByZero):
            percentage_change = None

    # Update the obj with the percentage_change
    obj.percentage_change = percentage_change
    obj.save()

    # Update the percentage_change on all affected RouteIndex objects
    # (they share the same index_date/base, but we'll keep it simple)

    return obj