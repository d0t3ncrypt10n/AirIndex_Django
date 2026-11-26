"""
Analytics app — Django Admin configuration.

Registers IndexBase, RouteIndex, and AirfareIndex models.
Syllabus alignment: Unit V — Django Admin.
"""

from django.contrib import admin
from .models import IndexBase, RouteIndex, AirfareIndex


@admin.register(IndexBase)
class IndexBaseAdmin(admin.ModelAdmin):
    """Admin interface for IndexBase model."""
    list_display = (
        'name', 'methodology_version',
        'base_period_start', 'base_period_end', 'created_at'
    )
    search_fields = ('name', 'methodology_version')
    readonly_fields = ('created_at',)


@admin.register(RouteIndex)
class RouteIndexAdmin(admin.ModelAdmin):
    """Admin interface for RouteIndex model."""
    list_display = (
        'route', 'index_date', 'index_value',
        'observation_count', 'avg_fare', 'index_base'
    )
    list_filter = ('index_base', 'index_date')
    search_fields = (
        'route__origin__iata_code',
        'route__destination__iata_code'
    )
    date_hierarchy = 'index_date'
    autocomplete_fields = ('route',)


@admin.register(AirfareIndex)
class AirfareIndexAdmin(admin.ModelAdmin):
    """Admin interface for AirfareIndex model."""
    list_display = (
        'index_date', 'index_value', 'percentage_change',
        'routes_included', 'total_observations', 'index_base'
    )
    list_filter = ('index_base',)
    date_hierarchy = 'index_date'
