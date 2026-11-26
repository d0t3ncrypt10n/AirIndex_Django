"""
Fares app scraping — parser.

HTML/response parsing helpers for fare data sources.

Syllabus alignment: Project-specific (Phase 8 — Data Collection).
"""

import re
from datetime import datetime
from typing import Optional

from bs4 import BeautifulSoup


def parse_price(text: str) -> Optional[str]:
    """
    Extract a numeric price string from text like '₹4,500.00' or '4500 INR'.

    Returns the digits/decimal part, or None if not found.
    """
    if not text:
        return None
    cleaned = re.sub(r'[^\d\.]', '', text.strip())
    match = re.search(r'\d+(?:\.\d{1,2})?', cleaned)
    return match.group(0) if match else None


def parse_date(text: str, formats=None) -> Optional[str]:
    """
    Parse a date string into 'YYYY-MM-DD'.

    Tries common formats; returns None if none match.
    """
    if not text:
        return None
    text = text.strip()
    if formats is None:
        formats = [
            '%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d %b %Y',
            '%d %B %Y', '%b %d, %Y', '%B %d, %Y',
        ]
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).strftime('%Y-%m-%d')
        except ValueError:
            continue
    return None


def parse_stops(text: str) -> Optional[int]:
    """
    Parse the number of stops from text like 'Non-stop', '1 stop', '2'.

    Returns 0 for non-stop, or the integer stops, or None.
    """
    if not text:
        return None
    text = text.strip().lower()
    if 'non' in text or 'direct' in text:
        return 0
    match = re.search(r'(\d+)', text)
    return int(match.group(1)) if match else None


def extract_text(element) -> str:
    """Safely extract stripped text from a BeautifulSoup element."""
    if element is None:
        return ''
    return element.get_text(strip=True)


def find_table_rows(soup: BeautifulSoup, table_selector: str = 'table'):
    """
    Yield row cell lists from an HTML table.

    Each row is a list of cell text strings.
    """
    table = soup.select_one(table_selector)
    if table is None:
        return
    for tr in table.find_all('tr')[1:]:  # skip header
        cells = [extract_text(td) for td in tr.find_all(['td', 'th'])]
        if any(cells):
            yield cells
