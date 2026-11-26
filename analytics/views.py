"""
Analytics app views.

Handles index pages and JSON API endpoints for chart data.

Syllabus alignment: Unit II — Views and URLs (JsonResponse endpoints).
"""

from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Avg, Count
from datetime import date, timedelta

from .models import IndexBase, RouteIndex, AirfareIndex
from airports.models import Route
from fares.models import FareObservation


# ---------------------------------------------------------------------------
# Analytics page
# ---------------------------------------------------------------------------
def analytics_index(request):
    """
    GET /analytics/

    Main analytics page: shows the latest aggregate index, recent route
    indices, and links to the JSON API endpoints consumed by the dashboard
    charts (Phase 10).
    """
    latest_index = AirfareIndex.objects.select_related('index_base').first()
    latest_route_indices = (
        RouteIndex.objects
        .select_related('route__origin', 'route__destination', 'index_base')
        .order_by('-index_date')[:10]
    )
    index_bases = IndexBase.objects.order_by('-created_at')

    context = {
        'page_title': 'Analytics — AIRINDEX INDIA',
        'latest_index': latest_index,
        'latest_route_indices': latest_route_indices,
        'index_bases': index_bases,
    }
    return render(request, 'analytics/index.html', context)


# ---------------------------------------------------------------------------
# Index base info page
# ---------------------------------------------------------------------------
def index_info(request):
    """
    GET /analytics/index/

    Displays index base definitions and methodology.
    """
    index_bases = IndexBase.objects.order_by('-created_at')
    context = {
        'page_title': 'Index Definition — AIRINDEX INDIA',
        'index_bases': index_bases,
    }
    return render(request, 'analytics/index_info.html', context)


# ---------------------------------------------------------------------------
# JSON API endpoints
# ---------------------------------------------------------------------------
def api_index(request):
    """
    GET /analytics/api/index/

    Returns aggregate airfare index values as JSON for the dashboard trend chart.

    Query params:
      - ?index_base=<id>  filter by index base
      - ?limit=<n>        max number of points (default 50)
    """
    index_base_id = request.GET.get('index_base')
    limit = int(request.GET.get('limit', 50) or 50)

    qs = AirfareIndex.objects.select_related('index_base').order_by('-index_date')
    if index_base_id:
        qs = qs.filter(index_base_id=index_base_id)

    data = [
        {
            'index_date': obj.index_date.isoformat(),
            'index_value': float(obj.index_value),
            'percentage_change': (
                float(obj.percentage_change) if obj.percentage_change is not None else None
            ),
            'routes_included': obj.routes_included,
            'total_observations': obj.total_observations,
        }
        for obj in qs[:limit]
    ]
    # Return oldest-first so charts draw left-to-right
    data.reverse()
    return JsonResponse({'results': data, 'count': len(data)})


def api_routes(request):
    """
    GET /analytics/api/routes/

    Returns the latest route-level index values as JSON for route comparison.

    Query params:
      - ?index_base=<id>  filter by index base
    """
    index_base_id = request.GET.get('index_base')

    qs = (
        RouteIndex.objects
        .select_related('route__origin', 'route__destination', 'index_base')
        .order_by('route__origin__iata_code', 'route__destination__iata_code', '-index_date')
    )
    if index_base_id:
        qs = qs.filter(index_base_id=index_base_id)

    # Keep only the latest value per route
    seen = set()
    data = []
    for obj in qs:
        key = (obj.route_id, obj.index_base_id)
        if key in seen:
            continue
        seen.add(key)
        data.append({
            'route_id': obj.route_id,
            'route': f"{obj.route.origin.iata_code} → {obj.route.destination.iata_code}",
            'index_date': obj.index_date.isoformat(),
            'index_value': float(obj.index_value),
            'avg_fare': float(obj.avg_fare) if obj.avg_fare is not None else None,
            'observation_count': obj.observation_count,
        })
    return JsonResponse({'results': data, 'count': len(data)})


def api_trends(request):
    """
    GET /analytics/api/trends/

    Returns historical trend points for a specific route as JSON.

    Query params:
      - ?route=<id>        route id (required)
      - ?index_base=<id>   filter by index base
      - ?limit=<n>         max points (default 50)
    """
    route_id = request.GET.get('route')
    index_base_id = request.GET.get('index_base')
    limit = int(request.GET.get('limit', 50) or 50)

    qs = (
        RouteIndex.objects
        .select_related('route__origin', 'route__destination', 'index_base')
        .order_by('-index_date')
    )
    if route_id:
        qs = qs.filter(route_id=route_id)
    if index_base_id:
        qs = qs.filter(index_base_id=index_base_id)

    data = [
        {
            'index_date': obj.index_date.isoformat(),
            'index_value': float(obj.index_value),
            'avg_fare': float(obj.avg_fare) if obj.avg_fare is not None else None,
            'observation_count': obj.observation_count,
        }
        for obj in qs[:limit]
    ]
    data.reverse()
    return JsonResponse({'results': data, 'count': len(data)})


# ---------------------------------------------------------------------------
# Airline Comparison page
# ---------------------------------------------------------------------------
def airline_comparison(request):
    """
    GET /analytics/airline-comparison/

    Displays airline comparison across routes with filters.
    """
    # Get filter parameters
    route_id = request.GET.get('route')
    period = request.GET.get('period', '30d')
    metric = request.GET.get('metric', 'avg_fare')

    # Build date filter
    period_days = {'30d': 30, '90d': 90, '180d': 180, '1y': 365}.get(period, 30)
    date_from = date.today() - timedelta(days=period_days)

    # Get routes for filter dropdown
    routes = Route.objects.filter(is_active=True).select_related('origin', 'destination').order_by('origin__iata_code', 'destination__iata_code')

    # Build queryset
    observations = FareObservation.objects.filter(
        departure_date__gte=date_from
    ).select_related('route__origin', 'route__destination', 'source')

    if route_id:
        observations = observations.filter(route_id=route_id)
        selected_route = routes.filter(pk=route_id).first()
        selected_route_display = f"{selected_route.origin.iata_code} → {selected_route.destination.iata_code}" if selected_route else ""
    else:
        selected_route_display = "All Routes"

    # Group by airline
    airline_data = observations.values('airline').annotate(
        avg_fare=Avg('price'),
        median_fare=Avg('price'),  # Simplified - would need percentile in production
        min_fare=Avg('price'),
        max_fare=Avg('price'),
        flights_per_day=Count('id'),
        observations=Count('id'),
    ).order_by('-observations')

    # Calculate market share
    total_flights = sum(a['flights_per_day'] for a in airline_data)
    for a in airline_data:
        a['market_share'] = round(a['flights_per_day'] / total_flights * 100, 1) if total_flights > 0 else 0
        a['code'] = a['airline'][:2].upper()

    # Prepare chart data
    chart_labels = [a['airline'] for a in airline_data]
    chart_values = [float(a['avg_fare']) for a in airline_data]

    context = {
        'page_title': 'Airline Comparison — AIRINDEX INDIA',
        'routes': routes,
        'selected_route': route_id,
        'selected_route_display': selected_route_display,
        'period': period,
        'period_display': {'30d': 'Last 30 Days', '90d': 'Last 90 Days', '180d': 'Last 180 Days', '1y': 'Last Year'}.get(period, 'Last 30 Days'),
        'metric': metric,
        'airline_data': airline_data,
        'airlines_count': len(airline_data),
        'fare_spread': max(chart_values) - min(chart_values) if chart_values else 0,
        'total_flights': total_flights,
        'data_age': '< 1h',
        'trend_labels': chart_labels,
        'trend_values': chart_values,
    }
    return render(request, 'analytics/airline_comparison.html', context)
