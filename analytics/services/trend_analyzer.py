"""
Analytics app services — trend analyzer.

Computes historical trend points for the AIRINDEX aggregate index
and for individual routes.

Syllabus alignment: Project-specific (Phase 9 — Index Calculation).
"""

from datetime import timedelta
from decimal import Decimal
from django.utils import timezone

from analytics.models import AirfareIndex, RouteIndex, IndexBase
from fares.models import FareObservation


def compute_trend_points(index_base=None, months: int = 6, points: int = None):
    """
    Compute historical trend points for the aggregate AIRINDEX.

    Returns a list of {'date': str, 'value': float} sorted oldest-first,
    suitable for Chart.js line charts.

    Parameters:
        index_base  — IndexBase instance; if None, uses the latest one.
        months      — look back this many months from today (default 6).
        points      — max number of points to return (default: all within window).
    """
    if index_base is None:
        index_base = IndexBase.objects.order_by('-created_at').first()
    if index_base is None:
        return []

    # We'll use AirfareIndex objects ordered by date.
    # If the user requested a recompute or there are insufficient points,
    # we can only return what's stored.

    qs = AirfareIndex.objects.filter(index_base=index_base).order_by('index_date')

    # Apply a time window based on months (approximate: 30.44 days per month)
    from datetime import date
    cutoff_date = date.today() - timedelta(days=months * 30.44)
    qs = qs.filter(index_date__gte=cutoff_date)

    # If points limit is set, take only the most recent N
    if points is not None:
        # qs is already ordered by index_date ASC; we want oldest-first for the chart
        # so we take the last N and then reverse
        qs = qs[-(points):] if qs.count() > points else qs

    data = []
    for obj in qs:
        data.append({
            'date': obj.index_date.isoformat(),
            'value': float(obj.index_value) if obj.index_value else None,
        })

    # Reverse to oldest-first
    data.reverse()
    return data


def compute_route_trend(route, index_base=None, months: int = 6):
    """
    Compute historical trend points for a specific route's RouteIndex.

    Returns a list of {'date': str, 'value': float} sorted oldest-first.
    """
    if index_base is None:
        index_base = IndexBase.objects.order_by('-created_at').first()
    if index_base is None:
        return []

    qs = (
        RouteIndex.objects
        .filter(route=route, index_base=index_base)
        .order_by('index_date')
    )

    from datetime import date
    cutoff_date = date.today() - timedelta(days=months * 30.44)
    qs = qs.filter(index_date__gte=cutoff_date)

    data = []
    for obj in qs:
        data.append({
            'date': obj.index_date.isoformat(),
            'value': float(obj.index_value) if obj.index_value else None,
        })

    data.reverse()
    return data


def compute_airline_analysis(index_base=None):
    """
    Aggregate analysis by airline from FareObservations.

    Returns a list of dicts:
        {'airline': str, 'avg_fare': float, 'observation_count': int}
    sorted by observation_count descending.
    """
    qs = (
        FareObservation.objects
        .values('airline')
        .annotate(
            avg_fare=Decimal('0') if not FareObservation.objects.exists() else None,  # placeholder
            observation_count=Count('id'),
        )
        .order_by('-observation_count')
    )

    # We'll use a simple annotate; the actual avg_fare computation:
    qs = (
        FareObservation.objects
        .values('airline')
        .annotate(
            avg_fare=Avg('price'),
            observation_count=Count('id'),
        )
        .order_by('-observation_count')
    )

    result = []
    for item in qs:
        result.append({
            'airline': item['airline'] or 'Unknown',
            'avg_fare': float(item['avg_fare']) if item['avg_fare'] is not None else 0.0,
            'observation_count': item['observation_count'],
        })
    return result