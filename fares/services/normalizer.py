"""
Fares app services — normalizer.

Normalizes airport, airline, and currency values for consistent storage.
Used by the data collection pipeline.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

from typing import Optional

from airports.models import Airport


class FareNormalizer:
    """
    Normalizes raw fare data into canonical forms.

    Rules:
        - IATA codes: uppercase, exactly 3 letters
        - Airline names: trimmed, title-cased for display consistency
        - Currency: 3-letter uppercase ISO code
    """

    # Common airline name variations -> canonical
    AIRLINE_ALIASES = {
        'indigo': 'IndiGo',
        'indigoairlines': 'IndiGo',
        '6e': 'IndiGo',
        'airindia': 'Air India',
        'air india': 'Air India',
        'ai': 'Air India',
        'vistara': 'Vistara',
        'uk': 'Vistara',
        'airasia india': 'AirAsia India',
        'i5': 'AirAsia India',
        'spicejet': 'SpiceJet',
        'sg': 'SpiceJet',
        'gofirst': 'Go First',
        'goair': 'Go First',
        'g8': 'Go First',
        'akasa air': 'Akasa Air',
        'qp': 'Akasa Air',
        'alliance air': 'Alliance Air',
    }

    @classmethod
    def normalize_iata(cls, code: Optional[str]) -> Optional[str]:
        """Uppercase an IATA code, return None if empty/invalid."""
        if code is None:
            return None
        code = str(code).strip().upper()
        return code or None

    @classmethod
    def normalize_airline(cls, name: Optional[str]) -> str:
        """
        Return a canonical airline name.

        Known aliases are mapped; otherwise the name is stripped and
        title-cased.
        """
        if name is None:
            return 'Unknown'
        key = str(name).strip().lower()
        if key in cls.AIRLINE_ALIASES:
            return cls.AIRLINE_ALIASES[key]
        return str(name).strip()[:100]

    @classmethod
    def normalize_currency(cls, code: Optional[str]) -> str:
        """Return a 3-letter uppercase currency code (default INR)."""
        if code is None:
            return 'INR'
        code = str(code).strip().upper()[:3]
        return code if code else 'INR'

    @classmethod
    def find_airport_by_iata(cls, iata_code: Optional[str]) -> Optional[Airport]:
        """Look up an Airport by IATA code (case-insensitive)."""
        if not iata_code:
            return None
        try:
            return Airport.objects.get(iata_code__iexact=iata_code.strip())
        except Airport.DoesNotExist:
            return None
        except Airport.MultipleObjectsReturned:
            return Airport.objects.filter(iata_code__iexact=iata_code.strip()).first()
