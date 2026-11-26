"""
Fares app scraping — adapters.

BaseFareAdapter abstract class plus a sample/mock adapter.
Real website adapters can be added here as needed.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger('fares')


class BaseFareAdapter(ABC):
    """
    Abstract base class for fare data source adapters.

    Each adapter represents one permitted data source (airline website,
    travel aggregator, API, etc.) and implements the fetch/parse cycle.

    Subclasses must implement:
        - fetch()        -> raw response text/JSON
        - parse(raw)     -> list of observation dicts
    """

    source_name = 'base'
    source_type = 'website'  # 'website' | 'api' | 'csv' | 'manual'
    base_url = ''

    def __init__(self, source=None, timeout: int = 30, headers: Optional[dict] = None):
        self.source = source
        self.timeout = timeout
        self.headers = headers or {
            'User-Agent': 'AIRINDEX INDIA Bot (academic project; contact: student@example.com)'
        }

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------
    @abstractmethod
    def fetch(self) -> str:
        """
        Fetch raw data from the source.

        Returns the raw response text (HTML or JSON).
        """
        raise NotImplementedError

    @abstractmethod
    def parse(self, raw: str) -> List[Dict]:
        """
        Parse raw response into a list of observation dicts.

        Each dict should contain keys understood by FareValidator:
            route_origin, route_destination, airline, price, currency,
            departure_date, cabin_class, stops, flight_number, ...
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Collection orchestration (shared)
    # ------------------------------------------------------------------
    def collect(self) -> Dict:
        """
        Run the full fetch -> parse cycle for this adapter.

        Returns a dict with:
            source, status, records_found, records_saved,
            records_rejected, error_summary
        """
        logger.info('Starting collection for adapter "%s"', self.source_name)
        raw = None
        try:
            raw = self.fetch()
            observations = self.parse(raw)
            logger.info(
                'Adapter "%s": parsed %d observations', self.source_name, len(observations)
            )
            return {
                'source': self.source_name,
                'status': 'success',
                'records_found': len(observations),
                'records_saved': 0,   # filled in by collector after save
                'records_rejected': 0,
                'observations': observations,
                'error_summary': '',
            }
        except Exception as exc:  # noqa: BLE001
            logger.exception('Adapter "%s" collection failed', self.source_name)
            return {
                'source': self.source_name,
                'status': 'failed',
                'records_found': 0,
                'records_saved': 0,
                'records_rejected': 0,
                'observations': [],
                'error_summary': str(exc),
            }

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------
    def _get(self, url: str, params: Optional[dict] = None) -> str:
        """Perform a GET request with timeout and headers."""
        resp = requests.get(url, params=params, headers=self.headers, timeout=self.timeout)
        resp.raise_for_status()
        return resp.text

    def _soup(self, html: str) -> BeautifulSoup:
        """Parse HTML into a BeautifulSoup object."""
        return BeautifulSoup(html, 'html.parser')


class MockFareAdapter(BaseFareAdapter):
    """
    Sample/mock adapter for development and testing.

    Returns a small fixed set of sample observations so the collection
    pipeline can be exercised without a live scraping source. This is the
    fallback when scraping is unavailable or prohibited (per project
    constraints: use authorized APIs, permitted datasets, or CSV import).
    """

    source_name = 'mock-sample'
    source_type = 'manual'

    def fetch(self) -> str:
        """Return a dummy payload (no network call)."""
        return 'mock'

    def parse(self, raw: str) -> List[Dict]:
        """Return a fixed list of sample observation dicts."""
        return [
            {
                'route_origin': 'DEL',
                'route_destination': 'BOM',
                'airline': 'IndiGo',
                'price': '4500.00',
                'currency': 'INR',
                'departure_date': '2026-12-01',
                'cabin_class': 'Economy',
                'stops': 0,
                'flight_number': '6E 2001',
            },
            {
                'route_origin': 'BOM',
                'route_destination': 'DEL',
                'airline': 'Air India',
                'price': '5200.50',
                'currency': 'INR',
                'departure_date': '2026-12-02',
                'cabin_class': 'Economy',
                'stops': 0,
                'flight_number': 'AI 801',
            },
            {
                'route_origin': 'DEL',
                'route_destination': 'BLR',
                'airline': 'Vistara',
                'price': '4800.00',
                'currency': 'INR',
                'departure_date': '2026-12-03',
                'cabin_class': 'Economy',
                'stops': 0,
                'flight_number': 'UK 621',
            },
        ]
