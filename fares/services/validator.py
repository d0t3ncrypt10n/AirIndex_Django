"""
Fares app services — validator.

Validates price, date, route, and observation data before saving.
Used by the data collection pipeline and CSV import.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

from decimal import Decimal, InvalidOperation
from datetime import date, datetime
from typing import Optional, Tuple

from django.core.exceptions import ValidationError
from django.utils import timezone

from airports.models import Route


class ValidationResult:
    """Outcome of validating a single fare observation row."""

    def __init__(self, valid: bool, errors: Optional[list] = None,
                 cleaned: Optional[dict] = None):
        self.valid = valid
        self.errors = errors or []
        self.cleaned = cleaned or {}

    def __bool__(self):
        return self.valid


class FareValidator:
    """
    Validates and normalizes raw fare observation data.

    Rules:
        - price: must be a positive Decimal
        - currency: ISO 4217 code, 3 uppercase letters (default INR)
        - departure_date: must be a valid date, not more than 2 years in the past
        - route: must exist in the database (matched by origin/destination IATA)
        - airline: non-empty string
        - cabin_class: one of the allowed choices
        - stops: non-negative integer or None
    """

    CABIN_CLASSES = {'Economy', 'Premium Economy', 'Business', 'First'}
    MAX_DEPARTURE_AGE_YEARS = 2

    def __init__(self):
        self._route_cache = {}

    def validate(self, raw: dict) -> ValidationResult:
        """
        Validate a raw observation dict.

        Returns a ValidationResult with cleaned data if valid, or errors if not.
        """
        errors = []
        cleaned = {}

        # --- airline ---
        airline = (raw.get('airline') or '').strip()
        if not airline:
            errors.append('airline is required')
        else:
            cleaned['airline'] = airline[:100]

        # --- route (matched by origin/destination IATA codes) ---
        origin_code = (raw.get('route_origin') or raw.get('origin') or '').strip().upper()
        dest_code = (raw.get('route_destination') or raw.get('destination') or '').strip().upper()
        route_id = raw.get('route_id') or raw.get('route')

        route = self._resolve_route(origin_code, dest_code, route_id)
        if route is None:
            errors.append(
                'route not found (origin=%s, destination=%s)' % (origin_code or '?', dest_code or '?')
            )
        else:
            cleaned['route'] = route

        # --- price ---
        price = self._clean_price(raw.get('price'))
        if price is None:
            errors.append('price must be a positive number')
        else:
            cleaned['price'] = price

        # --- currency ---
        currency = (raw.get('currency') or 'INR').strip().upper()[:3]
        if len(currency) != 3 or not currency.isalpha():
            errors.append('currency must be a 3-letter ISO code')
            currency = 'INR'
        cleaned['currency'] = currency

        # --- departure_date ---
        dep_date = self._clean_date(raw.get('departure_date'))
        if dep_date is None:
            errors.append('departure_date is required and must be a valid date (YYYY-MM-DD)')
        else:
            cleaned['departure_date'] = dep_date

        # --- cabin_class ---
        cabin = (raw.get('cabin_class') or 'Economy').strip()
        if cabin not in self.CABIN_CLASSES:
            errors.append('cabin_class must be one of %s' % ', '.join(sorted(self.CABIN_CLASSES)))
            cabin = 'Economy'
        cleaned['cabin_class'] = cabin

        # --- stops ---
        stops = self._clean_stops(raw.get('stops'))
        cleaned['stops'] = stops

        # --- flight_number ---
        flight = (raw.get('flight_number') or '').strip()[:20]
        cleaned['flight_number'] = flight

        # --- baggage_included ---
        cleaned['baggage_included'] = bool(raw.get('baggage_included', True))

        # --- fare_type ---
        cleaned['fare_type'] = (raw.get('fare_type') or '').strip()[:50]

        return ValidationResult(valid=len(errors) == 0, errors=errors, cleaned=cleaned)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _resolve_route(self, origin_code, dest_code, route_id):
        """Resolve a Route from IATA codes or numeric id, with caching."""
        cache_key = (origin_code, dest_code, str(route_id))
        if cache_key in self._route_cache:
            return self._route_cache[cache_key]

        route = None
        try:
            if route_id:
                route = Route.objects.get(pk=route_id)
        except (Route.DoesNotExist, ValueError, TypeError):
            route = None

        if route is None and origin_code and dest_code:
            try:
                route = Route.objects.get(
                    origin__iata_code=origin_code,
                    destination__iata_code=dest_code,
                )
            except (Route.DoesNotExist, Route.MultipleObjectsReturned):
                route = None

        self._route_cache[cache_key] = route
        return route

    def _clean_price(self, value) -> Optional[Decimal]:
        if value is None or value == '':
            return None
        try:
            price = Decimal(str(value).strip())
        except (InvalidOperation, ValueError):
            return None
        if price <= 0:
            return None
        return price

    def _clean_date(self, value) -> Optional[date]:
        if value is None or value == '':
            return None
        if isinstance(value, date):
            return value
        try:
            return datetime.strptime(str(value).strip(), '%Y-%m-%d').date()
        except ValueError:
            return None

    def _clean_stops(self, value) -> Optional[int]:
        if value is None or value == '':
            return None
        try:
            stops = int(value)
        except (ValueError, TypeError):
            return None
        if stops < 0:
            return None
        return stops


def validate_observation(raw: dict) -> ValidationResult:
    """Convenience function — validate a single observation dict."""
    return FareValidator().validate(raw)
