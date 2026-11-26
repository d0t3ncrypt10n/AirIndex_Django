"""
Analytics app models.

Models:
    IndexBase     — Defines an index methodology and base period.
    RouteIndex    — Historical route-level index values.
    AirfareIndex  — Historical aggregate (overall) index values.

Syllabus alignment: Unit V — Models, Migrations, ORM and Django Admin.

Index methodology:
    I(t) = 100 × Σ [w(i) × P(i,t) / P(i,0)]

    Where:
        I(t)    = index value at time t
        P(i,t)  = current comparable price for route i
        P(i,0)  = base-period comparable price for route i
        w(i)    = route weight (all weights sum to 1)
"""

from django.db import models
from django.core.validators import MinValueValidator


# ---------------------------------------------------------------------------
# IndexBase Model
# ---------------------------------------------------------------------------
class IndexBase(models.Model):
    """
    Defines the base period and methodology version for index calculations.

    Each index calculation references an IndexBase so results are
    reproducible and versioned. If the methodology changes, create a
    new IndexBase rather than editing an existing one.
    """
    name = models.CharField(
        max_length=120,
        help_text='Name of the index definition (e.g., "AIRINDEX v1.0").'
    )
    base_period_start = models.DateField(
        help_text='Start date of the base period for price comparison.'
    )
    base_period_end = models.DateField(
        help_text='End date of the base period for price comparison.'
    )
    methodology_version = models.CharField(
        max_length=30,
        help_text='Version identifier for the calculation methodology.'
    )
    notes = models.TextField(
        blank=True,
        help_text='Documentation of the methodology, weight source, and assumptions.'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='When this index definition was created.'
    )

    class Meta:
        verbose_name_plural = 'Index bases'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} (v{self.methodology_version})"

    def clean(self):
        """Validate that base period start is before end."""
        from django.core.exceptions import ValidationError
        if self.base_period_start and self.base_period_end:
            if self.base_period_start >= self.base_period_end:
                raise ValidationError(
                    'Base period start must be before the end date.'
                )
        super().clean()


# ---------------------------------------------------------------------------
# RouteIndex Model
# ---------------------------------------------------------------------------
class RouteIndex(models.Model):
    """
    A historical route-level index value for a specific date.

    Represents: I_route(t) = 100 × P(route, t) / P(route, 0)
    where P(route, 0) is the base-period average fare for the route.
    """
    route = models.ForeignKey(
        'airports.Route',
        on_delete=models.PROTECT,
        related_name='route_indices',
        help_text='The route this index value is for.'
    )
    index_base = models.ForeignKey(
        IndexBase,
        on_delete=models.PROTECT,
        related_name='route_indices',
        help_text='The index definition and base period used.'
    )
    index_date = models.DateField(
        help_text='The date this index value represents.'
    )
    index_value = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        help_text='Calculated route index value (100 = base period level).'
    )
    observation_count = models.PositiveIntegerField(
        default=0,
        help_text='Number of fare observations used in this calculation.'
    )
    avg_fare = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Average fare used for this index calculation.'
    )

    class Meta:
        verbose_name_plural = 'Route indices'
        ordering = ['-index_date']
        unique_together = [('route', 'index_base', 'index_date')]

    def __str__(self):
        return f"{self.route} — {self.index_date}: {self.index_value}"


# ---------------------------------------------------------------------------
# AirfareIndex Model
# ---------------------------------------------------------------------------
class AirfareIndex(models.Model):
    """
    The aggregate (overall) airfare price index value for a specific date.

    Represents: I(t) = 100 × Σ [w(i) × P(i,t) / P(i,0)]
    where the sum is over all active weighted routes.
    """
    index_base = models.ForeignKey(
        IndexBase,
        on_delete=models.PROTECT,
        related_name='airfare_indices',
        help_text='The index definition and base period used.'
    )
    index_date = models.DateField(
        help_text='The date this aggregate index value represents.'
    )
    index_value = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        help_text='Calculated aggregate index value (100 = base period level).'
    )
    percentage_change = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        null=True,
        blank=True,
        help_text='Percentage change from the previous index value.'
    )
    routes_included = models.PositiveIntegerField(
        default=0,
        help_text='Number of routes included in this aggregate calculation.'
    )
    total_observations = models.PositiveIntegerField(
        default=0,
        help_text='Total fare observations across all routes for this date.'
    )

    class Meta:
        verbose_name_plural = 'Airfare indices'
        ordering = ['-index_date']
        unique_together = [('index_base', 'index_date')]

    def __str__(self):
        change = ''
        if self.percentage_change is not None:
            sign = '+' if self.percentage_change >= 0 else ''
            change = f" ({sign}{self.percentage_change}%)"
        return f"AIRINDEX {self.index_date}: {self.index_value}{change}"
