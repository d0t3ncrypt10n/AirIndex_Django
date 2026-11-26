"""
Airports app — Django Admin configuration.

Registers Airport and Route models with search, filter, and display options.
Syllabus alignment: Unit V — Django Admin.
"""

from django.contrib import admin
from .models import Airport, Route


@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    """Admin interface for Airport model."""
    list_display = ('iata_code', 'name', 'city')
    list_filter = ('city',)
    search_fields = ('name', 'city', 'iata_code')
    ordering = ('iata_code',)


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    """Admin interface for Route model."""
    list_display = ('__str__', 'origin', 'destination', 'is_active', 'weight')
    list_filter = ('is_active',)
    search_fields = (
        'origin__iata_code', 'origin__city',
        'destination__iata_code', 'destination__city'
    )
    list_editable = ('is_active', 'weight')
    autocomplete_fields = ('origin', 'destination')
