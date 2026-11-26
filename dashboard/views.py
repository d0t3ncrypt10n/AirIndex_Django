"""
Dashboard views.

Renders the main landing page for AIRINDEX INDIA with live KPIs.

Syllabus alignment: Unit II — Views and URLs (Phase 4);
expanded in Phase 5 (templates) and Phase 10 (dashboard charts).
"""

from datetime import date
from django.shortcuts import render
from django.db.models import Count, Avg

from airports.models import Airport, Route
from fares.models import FareObservation, ScrapeRun
from analytics.models import AirfareIndex, RouteIndex


def dashboard_view(request):
    """
    Main dashboard page.
    Displays overview KPIs computed from live data, plus navigation.
    """
    total_airports = Airport.objects.count()
    active_routes = Route.objects.filter(is_active=True).count()
    total_observations = FareObservation.objects.count()
    latest_observation = FareObservation.objects.order_by('-collected_at').first()
    latest_run = ScrapeRun.objects.order_by('-started_at').first()
    latest_index = AirfareIndex.objects.order_by('-index_date').first()

    # Historical records for the index table
    historical_records = AirfareIndex.objects.select_related('index_base').order_by('-index_date')[:13]
    total_records = AirfareIndex.objects.count()

    context = {
        'page_title': 'AIRINDEX INDIA — Airfare Intelligence Dashboard',
        'kpis': {
            'current_index': (
                f"{latest_index.index_value}" if latest_index else '—'
            ),
            'index_change': (
                latest_index.percentage_change if (latest_index and latest_index.percentage_change is not None) else None
            ),
            'index_change_direction': (
                'up' if (latest_index and latest_index.percentage_change is not None and latest_index.percentage_change >= 0) else 'down'
            ),
            'monitored_routes': active_routes,
            'total_airports': total_airports,
            'total_observations': total_observations,
            'last_collection': (
                latest_observation.collected_at if latest_observation else None
            ),
            'last_run_status': (
                latest_run.get_status_display() if latest_run else '—'
            ),
        },
        'latest_index': latest_index,
        'latest_index_date': (
            latest_index.index_date if latest_index else None
        ),
        'recent_routes': (
            Route.objects.filter(is_active=True)
            .select_related('origin', 'destination')
            .annotate(obs_count=Count('fare_observations'))
            .order_by('-obs_count')[:5]
        ),
        'today_iso': date.today().isoformat(),
        'all_routes': (
            Route.objects.filter(is_active=True)
            .select_related('origin', 'destination')
            .order_by('origin__iata_code', 'destination__iata_code')
        ),
        'historical_records': historical_records,
        'total_records': total_records,
    }
    return render(request, 'dashboard/index.html', context)


def dashboard_analytics(request):
    """
    Analytics dashboard page.
    Shows aggregate and route-wise index values with chart placeholders.
    """
    latest_index = AirfareIndex.objects.select_related('index_base').first()
    route_indices = (
        RouteIndex.objects
        .select_related('route__origin', 'route__destination', 'index_base')
        .order_by('-index_date')[:20]
    )
    context = {
        'page_title': 'Analytics Dashboard — AIRINDEX INDIA',
        'latest_index': latest_index,
        'route_indices': route_indices,
    }
    return render(request, 'dashboard/analytics.html', context)


def dashboard_route_analysis(request):
    """
    Route analysis dashboard page.
    Compares fares across monitored routes.
    """
    routes = (
        Route.objects.filter(is_active=True)
        .select_related('origin', 'destination')
        .annotate(
            obs_count=Count('fare_observations'),
            avg_fare=Avg('fare_observations__price'),
        )
        .order_by('-obs_count')
    )
    context = {
        'page_title': 'Route Analysis — AIRINDEX INDIA',
        'routes': routes,
    }
    return render(request, 'dashboard/route_analysis.html', context)


def dashboard_airline_comparison(request):
    """
    Airline comparison dashboard page.
    Compares average fares by airline across routes.
    """
    from django.db.models import Avg, Count
    airline_stats = (
        FareObservation.objects
        .values('airline')
        .annotate(
            avg_fare=Avg('price'),
            obs_count=Count('id'),
        )
        .order_by('-obs_count')
    )
    context = {
        'page_title': 'Airline Comparison — AIRINDEX INDIA',
        'airline_stats': airline_stats,
    }
    return render(request, 'dashboard/airline_comparison.html', context)
