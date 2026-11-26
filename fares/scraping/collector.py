"""
Fares app scraping — collector.

Orchestrates the fare collection pipeline:
    Load Routes/Sources -> Adapter.fetch() -> Adapter.parse() -> Validate
    -> Normalize -> Deduplicate -> ORM Save -> Log Run

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

import logging
from datetime import timedelta
from decimal import Decimal
from typing import Optional
from django.utils import timezone

from airports.models import Route
from fares.models import DataSource, ScrapeRun, FareObservation
from fares.services import validator, normalizer, deduplicator
from fares.scraping.adapters import BaseFareAdapter, MockFareAdapter

logger = logging.getLogger('fares')


# Registry of available adapters keyed by source name.
ADAPTER_REGISTRY = {
    'mock-sample': MockFareAdapter,
}


def get_adapter_for_source(source: DataSource) -> BaseFareAdapter:
    """
    Return an adapter instance for the given DataSource.

    Falls back to MockFareAdapter when no real adapter is registered for
    the source (development / prohibited-scraping fallback).
    """
    adapter_cls = ADAPTER_REGISTRY.get(source.name.lower().replace(' ', '-'),
                                         MockFareAdapter)
    return adapter_cls(source=source)


def collect_source(source: DataSource) -> ScrapeRun:
    """
    Collect fares from a single data source.

    Creates a ScrapeRun, runs the adapter, validates/normalizes/deduplicates
    each observation, saves valid ones, and updates the ScrapeRun with counts.

    Returns the ScrapeRun instance.
    """
    scrape_run = ScrapeRun.objects.create(
        source=source,
        status='running',
        started_at=timezone.now(),
    )

    adapter = get_adapter_for_source(source)
    result = adapter.collect()

    records_saved = 0
    records_rejected = 0
    errors = []

    dedup = deduplicator.FareDeduplicator()

    for obs in result.get('observations', []):
        # Validate
        validation = validator.validate_observation(obs)
        if not validation.valid:
            records_rejected += 1
            errors.append('validation: %s' % '; '.join(validation.errors))
            continue

        cleaned = validation.cleaned

        # Normalize airline/currency (route already resolved by validator)
        cleaned['airline'] = normalizer.FareNormalizer.normalize_airline(
            cleaned.get('airline')
        )
        cleaned['currency'] = normalizer.FareNormalizer.normalize_currency(
            cleaned.get('currency')
        )

        # Deduplicate
        if dedup.is_duplicate(cleaned):
            records_rejected += 1
            errors.append('duplicate observation skipped')
            continue

        # Save
        try:
            FareObservation.objects.create(
                route=cleaned['route'],
                source=source,
                scrape_run=scrape_run,
                airline=cleaned['airline'],
                flight_number=cleaned.get('flight_number', ''),
                price=cleaned['price'],
                currency=cleaned['currency'],
                departure_date=cleaned['departure_date'],
                cabin_class=cleaned['cabin_class'],
                stops=cleaned.get('stops'),
                baggage_included=cleaned.get('baggage_included', True),
                fare_type=cleaned.get('fare_type', ''),
            )
            records_saved += 1
        except Exception as exc:  # noqa: BLE001
            records_rejected += 1
            errors.append('save: %s' % exc)
            logger.exception('Failed to save fare observation')

    # Finalize the scrape run
    scrape_run.completed_at = timezone.now()
    if records_rejected == 0 and records_saved == 0 and result['records_found'] == 0:
        scrape_run.status = 'failed'
        scrape_run.error_summary = 'No observations returned by adapter.'
    elif records_rejected == 0:
        scrape_run.status = 'success'
    elif records_saved > 0:
        scrape_run.status = 'partial'
    else:
        scrape_run.status = 'failed'
    scrape_run.records_found = result['records_found']
    scrape_run.records_saved = records_saved
    scrape_run.records_rejected = records_rejected
    scrape_run.error_summary = '\n'.join(errors[:50]) if errors else ''
    scrape_run.save()

    logger.info(
        'Collection run #%d for "%s": %d saved, %d rejected, status=%s',
        scrape_run.pk, source.name, records_saved, records_rejected, scrape_run.status
    )
    return scrape_run


def collect_all_active(limit_sources: Optional[int] = None):
    """
    Collect from all active data sources.

    Returns a list of ScrapeRun instances (one per source).
    """
    sources = DataSource.objects.filter(is_active=True)
    if limit_sources:
        sources = sources[:limit_sources]

    runs = []
    for source in sources:
        try:
            run = collect_source(source)
            runs.append(run)
        except Exception as exc:  # noqa: BLE001
            logger.exception('Collection failed for source "%s"', source.name)
            run = ScrapeRun.objects.create(
                source=source,
                status='failed',
                started_at=timezone.now(),
                completed_at=timezone.now(),
                error_summary=str(exc),
            )
            runs.append(run)
    return runs
