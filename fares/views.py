"""
Fares app views.

Handles fare history, CSV import, and manual collection trigger.

Syllabus alignment: Unit II — Views and URLs.
"""

import csv
import io
import logging
from decimal import Decimal, InvalidOperation
from datetime import date

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg
from django.utils import timezone

from airports.models import Route
from .models import DataSource, ScrapeRun, FareObservation
from .forms import CSVImportForm, FareFilterForm

logger = logging.getLogger('fares')


# ---------------------------------------------------------------------------
# Fare history view
# ---------------------------------------------------------------------------
def fare_history(request):
    """
    GET /fares/history/

    Lists fare observations with optional filtering via FareFilterForm
    (GET form — read-only, no CSRF required).

    Filters:
      - route            filter by route
      - airline          filter by airline (icontains)
      - date_from        filter departure_date >=
      - date_to          filter departure_date <=
      - cabin_class      filter by cabin class

    Results are ordered by collected_at descending.
    """
    form = FareFilterForm(request.GET)
    observations = (
        FareObservation.objects
        .select_related('route__origin', 'route__destination', 'source', 'scrape_run')
        .all()
    )

    if form.is_valid():
        route = form.cleaned_data.get('route')
        if route:
            observations = observations.filter(route=route)

        airline = form.cleaned_data.get('airline')
        if airline:
            observations = observations.filter(airline__icontains=airline)

        date_from = form.cleaned_data.get('date_from')
        if date_from:
            observations = observations.filter(departure_date__gte=date_from)

        date_to = form.cleaned_data.get('date_to')
        if date_to:
            observations = observations.filter(departure_date__lte=date_to)

        cabin_class = form.cleaned_data.get('cabin_class')
        if cabin_class:
            observations = observations.filter(cabin_class=cabin_class)

        sort = form.cleaned_data.get('sort')
        if sort == 'price_asc':
            observations = observations.order_by('price', '-collected_at')
        elif sort == 'price_desc':
            observations = observations.order_by('-price', '-collected_at')

    comparison = None
    filtered_count = observations.count()
    if filtered_count > 0:
        cheapest = observations.order_by('price').first()
        most_expensive = observations.order_by('-price').first()
        avg_price = observations.aggregate(avg=Avg('price'))['avg']
        comparison = {
            'cheapest': cheapest,
            'most_expensive': most_expensive,
            'avg_price': avg_price,
            'spread': most_expensive.price - cheapest.price,
            'count': filtered_count,
        }

    observations = observations[:200]
    has_filters = any(
        request.GET.get(k)
        for k in ('route', 'airline', 'date_from', 'date_to', 'cabin_class', 'sort')
    )

    context = {
        'page_title': 'Fare History — AIRINDEX INDIA',
        'observations': observations,
        'filter_form': form,
        'has_filters': has_filters,
        'comparison': comparison,
        'today_iso': date.today().isoformat(),
        'total_observations': FareObservation.objects.count(),
        'routes': Route.objects.filter(is_active=True).order_by('origin__iata_code'),
    }
    return render(request, 'fares/history.html', context)


# ---------------------------------------------------------------------------
# CSV import view
# ---------------------------------------------------------------------------
@require_http_methods(['GET', 'POST'])
@login_required
def csv_import(request):
    """
    GET /fares/import/   — show the CSV import form
    POST /fares/import/  — process an uploaded CSV of fare observations

    Expected CSV columns:
        route_origin, route_destination, airline, price, currency,
        departure_date, cabin_class, stops

    Uses CSVImportForm for validation and CSRF protection.
    """
    if request.method == 'POST':
        form = CSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.cleaned_data['csv_file']
            source = form.cleaned_data.get('source')

            decoded_file = csv_file.read().decode('utf-8-sig')
            reader = csv.DictReader(io.StringIO(decoded_file))

            records_saved = 0
            records_rejected = 0
            errors = []

            with transaction.atomic():
                scrape_run = ScrapeRun.objects.create(
                    source=source,
                    status='running',
                    started_at=timezone.now(),
                )
                try:
                    for row_num, row in enumerate(reader, start=2):
                        try:
                            route = Route.objects.get(
                                origin__iata_code=row.get('route_origin', '').strip().upper(),
                                destination__iata_code=row.get('route_destination', '').strip().upper(),
                            )
                        except (Route.DoesNotExist, ValueError):
                            route_id = (row.get('route') or '').strip()
                            try:
                                route = Route.objects.get(pk=route_id)
                            except (Route.DoesNotExist, ValueError, TypeError):
                                records_rejected += 1
                                errors.append(f'Row {row_num}: route not found')
                                continue

                        try:
                            price = Decimal((row.get('price') or '0').strip())
                            if price <= 0:
                                raise InvalidOperation
                        except (InvalidOperation, ValueError):
                            records_rejected += 1
                            errors.append(f'Row {row_num}: invalid price')
                            continue

                        departure_date = (row.get('departure_date') or '').strip() or None

                        FareObservation.objects.create(
                            route=route,
                            source=source,
                            scrape_run=scrape_run,
                            airline=(row.get('airline') or 'Unknown').strip(),
                            price=price,
                            currency=(row.get('currency') or 'INR').strip().upper()[:3],
                            departure_date=departure_date,
                            cabin_class=(row.get('cabin_class') or 'Economy').strip(),
                        )
                        records_saved += 1

                    scrape_run.completed_at = timezone.now()
                    scrape_run.status = 'success' if records_rejected == 0 else 'partial'
                    scrape_run.records_found = records_saved + records_rejected
                    scrape_run.records_saved = records_saved
                    scrape_run.records_rejected = records_rejected
                    scrape_run.error_summary = '\n'.join(errors[:20]) if errors else ''
                    scrape_run.save()

                    messages.success(
                        request,
                        f'Import complete: {records_saved} saved, {records_rejected} rejected.'
                    )
                    return redirect('fares:fare-history')

                except Exception as exc:  # noqa: BLE001
                    scrape_run.completed_at = timezone.now()
                    scrape_run.status = 'failed'
                    scrape_run.error_summary = str(exc)
                    scrape_run.save()
                    logger.exception('CSV import failed')
                    messages.error(request, f'Import failed: {exc}')
    else:
        form = CSVImportForm()

    context = {
        'page_title': 'CSV Import — AIRINDEX INDIA',
        'form': form,
        'sources': DataSource.objects.filter(is_active=True).order_by('name'),
        'routes': Route.objects.order_by('origin__iata_code', 'destination__iata_code'),
    }
    return render(request, 'fares/import.html', context)


# ---------------------------------------------------------------------------
# Manual collection trigger
# ---------------------------------------------------------------------------
@require_POST
@login_required
def collect_airfares(request):
    """
    POST /fares/collect/

    Manually triggers a fare collection run. In Phase 8 this will dispatch
    to the scraping adapters; for now it creates a ScrapeRun record and
    logs the attempt (CSV import is the fallback data path).
    """
    source_id = request.POST.get('source')
    try:
        source = DataSource.objects.get(pk=source_id, is_active=True)
    except (DataSource.DoesNotExist, ValueError, TypeError):
        return JsonResponse(
            {'error': 'Please select an active data source.'},
            status=400,
        )

    scrape_run = ScrapeRun.objects.create(
        source=source,
        status='pending',
        started_at=timezone.now(),
    )

    logger.info(
        'Manual collection triggered for source "%s" (run #%d)',
        source.name,
        scrape_run.pk,
    )

    messages.success(
        request,
        f'Collection run #{scrape_run.pk} created for "{source.name}". '
        'Run the collect_airfares management command to execute.'
    )
    return redirect('fares:fare-history')


# ---------------------------------------------------------------------------
# Collection Dashboard view
# ---------------------------------------------------------------------------
@login_required
def collection_dashboard(request):
    """
    GET /fares/collection/

    Data collection dashboard showing scraping daemon status,
    connector health, and audit logs.
    """
    from django.db.models import Count, Avg, Max
    from django.utils import timezone
    from datetime import timedelta

    # Get latest scrape runs per source
    latest_runs = (
        ScrapeRun.objects
        .select_related('source')
        .order_by('source', '-started_at')
    )
    
    # Get one latest run per source
    seen_sources = set()
    source_runs = []
    for run in latest_runs:
        if run.source_id not in seen_sources:
            seen_sources.add(run.source_id)
            source_runs.append(run)

    # Aggregate stats
    total_runs_30d = ScrapeRun.objects.filter(
        started_at__gte=timezone.now() - timedelta(days=30)
    ).count()
    
    success_runs = ScrapeRun.objects.filter(
        started_at__gte=timezone.now() - timedelta(days=30),
        status='success'
    ).count()
    
    total_records = ScrapeRun.objects.filter(
        started_at__gte=timezone.now() - timedelta(days=30)
    ).aggregate(total=Count('records_saved'))['total'] or 0

    avg_duration = ScrapeRun.objects.filter(
        started_at__gte=timezone.now() - timedelta(days=30),
        status='success',
        completed_at__isnull=False
    ).extra(
        select={'duration': "EXTRACT(EPOCH FROM (completed_at - started_at)) / 60"}
    ).aggregate(avg=Avg('duration'))['avg'] or 0

    # Recent runs for audit log
    recent_runs = ScrapeRun.objects.select_related('source').order_by('-started_at')[:20]

    context = {
        'page_title': 'Data Collection — AIRINDEX INDIA',
        'source_runs': source_runs,
        'total_runs_30d': total_runs_30d,
        'success_rate': (success_runs / total_runs_30d * 100) if total_runs_30d > 0 else 0,
        'total_records': total_records,
        'avg_duration': round(avg_duration, 1),
        'recent_runs': recent_runs,
    }
    return render(request, 'fares/collection.html', context)
