"""
Dashboard app forms.

DateRangeFilterForm, RouteFilterForm — forms for dashboard filtering.

Syllabus alignment: Unit IV — Forms in Django.
"""

from django import forms
from django.core.exceptions import ValidationError

from airports.models import Route


class DateRangeFilterForm(forms.Form):
    """
    GET form for filtering dashboard data by date range.

    GET forms do not require CSRF (read-only, idempotent).
    """

    date_from = forms.DateField(
        required=False,
        label='From',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )
    date_to = forms.DateField(
        required=False,
        label='To',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )

    def clean(self):
        cleaned = super().clean()
        date_from = cleaned.get('date_from')
        date_to = cleaned.get('date_to')
        if date_from and date_to and date_from > date_to:
            raise ValidationError('"From" date must be before "To" date.')
        return cleaned


class RouteFilterForm(forms.Form):
    """
    GET form for filtering dashboard data by route.
    """

    route = forms.ModelChoiceField(
        queryset=Route.objects.filter(is_active=True).order_by(
            'origin__iata_code', 'destination__iata_code'
        ),
        required=False,
        label='Route',
        empty_label='All routes',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
