"""
Airports app models.

Models:
    Airport — Represents an Indian airport with IATA code.
    Route   — A directional domestic route between two airports.

Syllabus alignment: Unit V — Models, Migrations, ORM and Django Admin.
"""

import re
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator


# ---------------------------------------------------------------------------
# Validators
# ---------------------------------------------------------------------------
iata_validator = RegexValidator(
    regex=r'^[A-Z]{3}$',
    message='IATA code must be exactly 3 uppercase letters (e.g., DEL, BOM).'
)


# ---------------------------------------------------------------------------
# Airport Model
# ---------------------------------------------------------------------------
class Airport(models.Model):
    """
    An Indian airport identified by its 3-letter IATA code.

    Examples:
        DEL — Indira Gandhi International Airport, New Delhi
        BOM — Chhatrapati Shivaji Maharaj International Airport, Mumbai
    """
    name = models.CharField(
        max_length=160,
        help_text='Full official airport name.'
    )
    city = models.CharField(
        max_length=100,
        help_text='City where the airport is located.'
    )
    iata_code = models.CharField(
        max_length=3,
        unique=True,
        validators=[iata_validator],
        help_text='3-letter IATA airport code (uppercase).'
    )

    class Meta:
        ordering = ['iata_code']

    def __str__(self):
        return f"{self.city} ({self.iata_code})"

    def clean(self):
        """Ensure IATA code is always stored as uppercase."""
        if self.iata_code:
            self.iata_code = self.iata_code.upper()
        super().clean()

    def save(self, *args, **kwargs):
        """Normalize IATA code before saving."""
        if self.iata_code:
            self.iata_code = self.iata_code.upper()
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# Route Model
# ---------------------------------------------------------------------------
class Route(models.Model):
    """
    A directional domestic route between two Indian airports.

    Example: DEL → BOM (Delhi to Mumbai)

    Constraints:
        - Origin and destination must be different airports.
        - Each origin-destination pair must be unique.
        - Weight is used for index calculation (weights should sum to 1).
    """
    origin = models.ForeignKey(
        Airport,
        on_delete=models.PROTECT,
        related_name='origin_routes',
        help_text='Departure airport.'
    )
    destination = models.ForeignKey(
        Airport,
        on_delete=models.PROTECT,
        related_name='destination_routes',
        help_text='Arrival airport.'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this route is actively monitored for fare collection.'
    )
    weight = models.DecimalField(
        max_digits=8,
        decimal_places=6,
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Route weight for index calculation. Active route weights should sum to 1.'
    )

    class Meta:
        unique_together = [('origin', 'destination')]
        ordering = ['origin__iata_code', 'destination__iata_code']

    def __str__(self):
        return f"{self.origin.iata_code} → {self.destination.iata_code}"

    def clean(self):
        """Validate that origin and destination are different airports."""
        if self.origin_id and self.destination_id:
            if self.origin_id == self.destination_id:
                raise ValidationError(
                    'Origin and destination airports must be different.'
                )
        super().clean()
