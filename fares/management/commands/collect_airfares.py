"""
Fares management command: collect_airfares.

Triggers fare collection from all active data sources.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
Usage:
    python manage.py collect_airfares
    python manage.py collect_airfares --limit 1   # collect from 1 source only
"""

import logging
from django.core.management.base import BaseCommand
from django.utils import timezone

from fares.scraping.collector import collect_all_active

logger = logging.getLogger('fares.Command')


class Command(BaseCommand):
    help = 'Collect airfare observations from all active data sources.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Limit the number of sources to collect from (useful for testing).',
        )

    def handle(self, *args, **options):
        limit = options.get('limit')
        self.stdout.write(
            self.style.SUCCESS(
                f'Starting airfare collection '
                f'{(limit or "all active")} source(s)...'
            )
        )
        runs = collect_all_active(limit_sources=limit)
        for run in runs:
            status_msg = run.get_status_display() if hasattr(run, 'get_status_display') else run.status
            self.stdout.write(
                f'Run #{run.pk} — {run.source.name}: {run.records_saved} saved, '
                f'{run.records_rejected} rejected — {status_msg}'
            )
        self.stdout.write(
            self.style.SUCCESS('Collection complete.')
        )