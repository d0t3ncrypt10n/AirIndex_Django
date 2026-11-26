"""
Fares app forms.

CSVImportForm, FareFilterForm, DataSourceForm — forms for fare import,
filtering, and data source management.

Syllabus alignment: Unit IV — Forms in Django.
"""

import csv
import io

from django import forms
from django.core.exceptions import ValidationError

from airports.models import Route
from .models import DataSource


class CSVImportForm(forms.Form):
    """
    Form for importing fare observations from a CSV file.

    Expected CSV columns:
        route_origin, route_destination, airline, price, currency,
        departure_date, cabin_class, stops
    """

    csv_file = forms.FileField(
        label='CSV file',
        help_text='Upload a .csv export of fare observations.',
        widget=forms.ClearableFileInput(attrs={'accept': '.csv'}),
    )
    source = forms.ModelChoiceField(
        queryset=DataSource.objects.filter(is_active=True).order_by('name'),
        required=False,
        label='Data source',
        help_text='Which source provided this data (used for traceability).',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    def clean_csv_file(self):
        f = self.cleaned_data.get('csv_file')
        if f is None:
            raise ValidationError('Please select a CSV file to import.')
        if not f.name.lower().endswith('.csv'):
            raise ValidationError('Only .csv files are accepted.')
        # Validate the file can be parsed as CSV with the expected header.
        try:
            decoded = f.read().decode('utf-8-sig')
            reader = csv.DictReader(io.StringIO(decoded))
            header = reader.fieldnames or []
            required = {'route_origin', 'route_destination', 'airline', 'price', 'departure_date'}
            missing = required - set(header)
            if missing:
                raise ValidationError(
                    'CSV is missing required columns: %s' % ', '.join(sorted(missing))
                )
        except UnicodeDecodeError:
            raise ValidationError('Unable to read the file as UTF-8.')
        finally:
            f.seek(0)
        return f


class FareFilterForm(forms.Form):
    """
    GET form for filtering fare history.

    GET forms do not require CSRF (read-only, idempotent).
    """

    route = forms.ModelChoiceField(
        queryset=Route.objects.none(),
        required=False,
        label='Route',
        empty_label='All routes',
    )
    airline = forms.CharField(
        required=False,
        label='Airline',
        widget=forms.TextInput(attrs={'placeholder': 'e.g. IndiGo'}),
    )
    date_from = forms.DateField(
        required=False,
        label='From',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    date_to = forms.DateField(
        required=False,
        label='To',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    cabin_class = forms.ChoiceField(
        required=False,
        label='Cabin class',
        choices=[('', 'All'), ('Economy', 'Economy'), ('Premium Economy', 'Premium Economy'),
                 ('Business', 'Business'), ('First', 'First')],
    )
    sort = forms.ChoiceField(
        required=False,
        label='Sort by',
        choices=[
            ('', 'Latest collected'),
            ('price_asc', 'Price: Low to High (Cheapest first)'),
            ('price_desc', 'Price: High to Low (Most expensive first)'),
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['route'].queryset = Route.objects.filter(
            is_active=True
        ).order_by('origin__iata_code', 'destination__iata_code')

    def clean(self):
        cleaned = super().clean()
        date_from = cleaned.get('date_from')
        date_to = cleaned.get('date_to')
        if date_from and date_to and date_from > date_to:
            raise ValidationError('"From" date must be before "To" date.')
        return cleaned


class DataSourceForm(forms.ModelForm):
    """
    ModelForm for creating/editing DataSource instances.
    """

    class Meta:
        model = DataSource
        fields = ['name', 'website', 'source_type', 'is_active', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
            'source_type': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
