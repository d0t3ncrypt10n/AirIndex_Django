"""
Fares app — Django Admin configuration.

Registers DataSource, ScrapeRun, and FareObservation models with
search, filter, inline, and display options.
Syllabus alignment: Unit V — Django Admin.
"""

from django.contrib import admin
from .models import DataSource, ScrapeRun, FareObservation


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    """Admin interface for DataSource model."""
    list_display = ('name', 'source_type', 'is_active', 'website')
    list_filter = ('source_type', 'is_active')
    search_fields = ('name',)
    list_editable = ('is_active',)


class FareObservationInline(admin.TabularInline):
    """Inline display of fare observations within a ScrapeRun."""
    model = FareObservation
    extra = 0
    readonly_fields = (
        'route', 'airline', 'price', 'currency',
        'departure_date', 'collected_at', 'cabin_class'
    )
    fields = readonly_fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ScrapeRun)
class ScrapeRunAdmin(admin.ModelAdmin):
    """Admin interface for ScrapeRun model."""
    list_display = (
        'id', 'source', 'status', 'started_at',
        'records_found', 'records_saved', 'records_rejected'
    )
    list_filter = ('status', 'source')
    search_fields = ('source__name', 'error_summary')
    readonly_fields = ('started_at',)
    date_hierarchy = 'started_at'
    inlines = [FareObservationInline]


@admin.register(FareObservation)
class FareObservationAdmin(admin.ModelAdmin):
    """Admin interface for FareObservation model."""
    list_display = (
        'airline', 'route', 'price', 'currency',
        'departure_date', 'cabin_class', 'collected_at'
    )
    list_filter = ('airline', 'cabin_class', 'currency', 'source')
    search_fields = ('airline', 'route__origin__iata_code', 'route__destination__iata_code')
    date_hierarchy = 'collected_at'
    readonly_fields = ('collected_at',)
    autocomplete_fields = ('route', 'source', 'scrape_run')
