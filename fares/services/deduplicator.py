"""
Fares app services — deduplicator.

Detects duplicate fare observations before saving, so the same fare
collected twice is not stored as two records.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

from django.db.models import Q

from fares.models import FareObservation


class FareDeduplicator:
    """
    Detects duplicate fare observations.

    A duplicate is defined as an existing observation with the same
    route, airline, price, currency, departure_date, and cabin_class
    collected within the dedup window (default 24 hours).
    """

    def __init__(self, dedup_window_hours: int = 24):
        self.dedup_window_hours = dedup_window_hours

    def is_duplicate(self, observation_data: dict) -> bool:
        """
        Return True if an equivalent observation already exists within
        the deduplication window.
        """
        route = observation_data.get('route')
        airline = observation_data.get('airline')
        price = observation_data.get('price')
        currency = observation_data.get('currency')
        departure_date = observation_data.get('departure_date')
        cabin_class = observation_data.get('cabin_class')

        if not all([route, airline, price is not None, departure_date, cabin_class]):
            # Cannot reliably dedupe without core fields; treat as not-duplicate
            return False

        from django.utils import timezone
        from datetime import timedelta

        window_start = timezone.now() - timedelta(hours=self.dedup_window_hours)

        qs = FareObservation.objects.filter(
            route=route,
            airline=airline,
            price=price,
            currency=currency,
            departure_date=departure_date,
            cabin_class=cabin_class,
            collected_at__gte=window_start,
        )
        return qs.exists()

    def find_existing(self, observation_data: dict):
        """
        Return the existing matching observation, or None.
        """
        route = observation_data.get('route')
        airline = observation_data.get('airline')
        price = observation_data.get('price')
        currency = observation_data.get('currency')
        departure_date = observation_data.get('departure_date')
        cabin_class = observation_data.get('cabin_class')

        if not all([route, airline, price is not None, departure_date, cabin_class]):
            return None

        from django.utils import timezone
        from datetime import timedelta

        window_start = timezone.now() - timedelta(hours=self.dedup_window_hours)

        return (
            FareObservation.objects
            .filter(
                route=route,
                airline=airline,
                price=price,
                currency=currency,
                departure_date=departure_date,
                cabin_class=cabin_class,
                collected_at__gte=window_start,
            )
            .first()
        )
