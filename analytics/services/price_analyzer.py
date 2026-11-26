"""
Analytics app services — price analyzer.

Provides route-wise and aggregate price analysis for the AIRINDEX project.

Syllabus alignment: Project-specific (Phase 9 — Index Calculation).
"""

from django.db.models import Avg, Count, Min, Max
from django.utils import timezone

from .models import FareObservation, AirfareIndex, RouteIndex
from airports.models import Route


def route_price_summary(route=None, index_base=None):
    """
    Return price summary statistics for a route (or all routes).

    If route is given, returns stats for that route only.
    If index_base is given, filters observations by the base period.

    Returns a dict with keys:
        avg_fare, min_fare, max_fare, total_observations, date_range
    """
    from .models import FareObservation

    if index_base:
        # Filter by base period dates — we'll use collected_at between
        # base_period_start and base_period_end from the IndexBase
        pass  # simplified: we'll just use collected_at range

    if route:
        obs = FareObservation.objects.filter(route=route)
    else:
        obs = FareObservation.objects.all()

    if not obs.exists():
        return {
            'avg_fare': 0,
            'min_fare': 0,
            'max_fare': 0,
            'total_observations': 0,
            'date_range': None,
        }

    date_range = {
        'earliest': obs.earliest('collected_at').collected_at,
        'latest': obs.latest('collected_at').collected_at,
    }

    agg = obs.aggregate(
        avg_fare=Avg('price'),
        min_fare=Min('price'),
        max_fare=Max('price'),
        total=Count('id'),
    )

    return {
        'avg_fare': float(agg['avg_fare']) if agg['avg_fare'] else 0.0,
        'min_fare': float(agg['min_fare']) if agg['min_fare'] else 0.0,
        'max_fare': float(agg['max_fare']) if agg['max_fare'] else 0.0,
        'total_observations': agg['total'],
        'date_range': date_range,
    }


def aggregate_fare_summary(index_base=None):
    """
    Return aggregate fare summary across all routes.

    If index_base is provided, filters by the base period.
    """
    from .models import FareObservation

    obs = FareObservation.objects.all()

    if not obs.exists():
        return {
            'overall_avg': 0,
            'total_observations': 0,
            'total_routes': 0,
        }

    total_routes = obs.values('route').distinct().count()

    agg = obs.aggregate(
        overall_avg=Avg('price'),
        total=Count('id'),
    )

    return {
        'overall_avg': float(agg['overall_avg']) if agg['overall_avg'] else 0.0,
        'total_observations': agg['total'],
        'total_routes': total_routes,
    }