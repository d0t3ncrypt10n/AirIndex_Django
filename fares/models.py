"""
Fares app models.

Models:
    DataSource       — A permitted data source (website, API, CSV).
    ScrapeRun        — Logs each collection attempt with status and counts.
    FareObservation  — A single timestamped airfare observation.

Syllabus alignment: Unit V — Models, Migrations, ORM and Django Admin.
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


# ---------------------------------------------------------------------------
# DataSource Model
# ---------------------------------------------------------------------------
class DataSource(models.Model):
    """
    A permitted source of airfare data.

    Can be a website (scraping), API, or CSV import.
    Source credentials must NEVER be stored in plaintext in the database.
    """
    SOURCE_TYPE_CHOICES = [
        ('website', 'Website (Scraping)'),
        ('api', 'API'),
        ('csv', 'CSV Import'),
        ('manual', 'Manual Entry'),
    ]

    name = models.CharField(
        max_length=120,
        help_text='Name of the data source (e.g., "Airline XYZ Website").'
    )
    website = models.URLField(
        blank=True,
        help_text='URL of the data source (if applicable).'
    )
    source_type = models.CharField(
        max_length=40,
        choices=SOURCE_TYPE_CHOICES,
        default='csv',
        help_text='Type of data source.'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this source is currently enabled for collection.'
    )
    notes = models.TextField(
        blank=True,
        help_text='Notes about access permissions, rate limits, or terms.'
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_source_type_display()})"


# ---------------------------------------------------------------------------
# ScrapeRun Model
# ---------------------------------------------------------------------------
class ScrapeRun(models.Model):
    """
    Logs a single collection attempt from a data source.

    Tracks start/end times, status, record counts, and any errors.
    This provides traceability for debugging collection issues.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('partial', 'Partial'),
        ('failed', 'Failed'),
    ]

    source = models.ForeignKey(
        DataSource,
        on_delete=models.PROTECT,
        related_name='scrape_runs',
        help_text='The data source this run collected from.'
    )
    started_at = models.DateTimeField(
        default=timezone.now,
        help_text='When the collection attempt started.'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the collection attempt finished.'
    )
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default='pending',
        help_text='Outcome of the collection run.'
    )
    records_found = models.PositiveIntegerField(
        default=0,
        help_text='Total fare records found during collection.'
    )
    records_saved = models.PositiveIntegerField(
        default=0,
        help_text='Records successfully saved after validation.'
    )
    records_rejected = models.PositiveIntegerField(
        default=0,
        help_text='Records rejected during validation.'
    )
    error_summary = models.TextField(
        blank=True,
        help_text='Summary of errors encountered during collection.'
    )

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"Run #{self.pk} — {self.source.name} ({self.status})"

    @property
    def duration(self):
        """Return the duration of the scrape run, if completed."""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None


# ---------------------------------------------------------------------------
# FareObservation Model
# ---------------------------------------------------------------------------
class FareObservation(models.Model):
    """
    A single timestamped airfare observation.

    Each observation records the price seen for a specific route, airline,
    travel date, and cabin class. Historical observations are NEVER
    overwritten — new collections create new records.

    Includes a link to the ScrapeRun that created it, enabling full
    traceability from observation back to collection attempt.
    """
    CABIN_CLASS_CHOICES = [
        ('Economy', 'Economy'),
        ('Premium Economy', 'Premium Economy'),
        ('Business', 'Business'),
        ('First', 'First'),
    ]

    route = models.ForeignKey(
        'airports.Route',
        on_delete=models.PROTECT,
        related_name='fare_observations',
        help_text='The route this observation belongs to.'
    )
    source = models.ForeignKey(
        DataSource,
        on_delete=models.PROTECT,
        related_name='fare_observations',
        help_text='The data source that provided this observation.'
    )
    scrape_run = models.ForeignKey(
        ScrapeRun,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='observations',
        help_text='The collection run that created this observation.'
    )
    airline = models.CharField(
        max_length=100,
        help_text='Airline name (e.g., "IndiGo", "Air India").'
    )
    flight_number = models.CharField(
        max_length=20,
        blank=True,
        help_text='Flight number if available (e.g., "6E 2001").'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Fare price in the specified currency. Must be positive.'
    )
    currency = models.CharField(
        max_length=3,
        default='INR',
        help_text='ISO 4217 currency code (default: INR).'
    )
    departure_date = models.DateField(
        help_text='Scheduled departure date for this fare.'
    )
    collected_at = models.DateTimeField(
        default=timezone.now,
        help_text='Timestamp when this fare was collected (timezone-aware).'
    )
    cabin_class = models.CharField(
        max_length=30,
        choices=CABIN_CLASS_CHOICES,
        default='Economy',
        help_text='Cabin class of the fare.'
    )
    stops = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text='Number of stops (0 = non-stop, 1 = one stop, etc.).'
    )
    baggage_included = models.BooleanField(
        default=True,
        help_text='Whether check-in baggage is included in the fare.'
    )
    fare_type = models.CharField(
        max_length=50,
        blank=True,
        help_text='Fare type/family if available (e.g., "Saver", "Flexi").'
    )

    class Meta:
        ordering = ['-collected_at']
        indexes = [
            models.Index(
                fields=['route', 'departure_date'],
                name='fare_route_departure_idx'
            ),
            models.Index(
                fields=['collected_at'],
                name='fare_collected_at_idx'
            ),
            models.Index(
                fields=['airline'],
                name='fare_airline_idx'
            ),
        ]

    def __str__(self):
        return (
            f"{self.airline} {self.route} — "
            f"₹{self.price} on {self.departure_date}"
        )
