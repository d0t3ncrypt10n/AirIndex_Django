"""
Tests for the fares app.

Syllabus alignment: Unit IV — Forms in Django; Unit VIII — Data Collection (Phase 8).
"""

from django.test import TestCase
from django.urls import reverse
from django.core.files.uploaded import SimpleUploadedFile
from decimal import Decimal
import csv
import io

from .models import DataSource, ScrapeRun, FareObservation
from .forms import CSVImportForm, FareFilterForm
from airports.models import Route


class DataSourceModelTest(TestCase):
    """Tests for DataSource model."""

    def test_create_data_source(self):
        """DataSource can be created with valid data."""
        source = DataSource.objects.create(
            name="Test Source",
            source_type='csv',
            is_active=True,
        )
        self.assertEqual(str(source), f"{source.name} (CSV Import)")


class FareFilterFormTest(TestCase):
    """Tests for FareFilterForm."""

    def test_filter_form_valid(self):
        """Filter form with valid data."""
        form = FareFilterForm(data={
            'route': '',
            'airline': '',
            'date_from': '',
            'date_to': '',
            'cabin_class': '',
        })
        self.assertTrue(form.is_valid())

    def test_filter_form_date_range(self):
        """Filter form rejects date_from > date_to."""
        form = FareFilterForm(data={
            'route': '',
            'airline': '',
            'date_from': '2026-12-05',
            'date_to': '2026-12-01',
            'cabin_class': 'Economy',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_from', form.errors)


class CSVImportFormTest(TestCase):
    """Tests for CSVImportForm."""

    def test_csv_import_form_valid_csv(self):
        """CSV import form accepts valid CSV."""
        csv_content = "route_origin,route_destination,airline,price,currency,departure_date,cabin_class,stops\nDEL,BOM,IndiGo,4500.00,INR,2026-12-01,Economy,0\n"
        file = SimpleUploadedFile("test.csv", csv_content.encode())
        form = CSVImportForm(data={'csv_file': file, 'source': ''})
        # source is optional, test without it
        # Actually source is required in the form, let me check...
        # The form has source as ModelChoiceField required=False, so it should work
        self.assertTrue(form.is_valid())

    def test_csv_import_form_invalid_extension(self):
        """CSV import form rejects non-CSV files."""
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(suffix='.txt') as tmp:
            tmp.write(b"not a csv")
            tmp.flush()
            with open(tmp.name, 'rb') as f:
                form = CSVImportForm(data={'csv_file': f})
                self.assertFalse(form.is_valid())


class ScrapeRunModelTest(TestCase):
    """Tests for ScrapeRun model."""

    def setUp(self):
        from airports.models import Airport
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)

    def test_scrape_run_creation(self):
        """ScrapeRun can be created."""
        source = DataSource.objects.create(name="Test Source", source_type='csv', is_active=True)
        run = ScrapeRun.objects.create(source=source, status='pending', started_at='2026-11-26')
        self.assertEqual(run.get_status_display(), 'Pending')


class FareObservationModelTest(TestCase):
    """Tests for FareObservation model."""

    def setUp(self):
        from airports.models import Airport
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.source = DataSource.objects.create(name="Test Source", source_type='csv', is_active=True)

    def test_fare_observation_creation(self):
        """FareObservation can be created with valid data."""
        obs = FareObservation.objects.create(
            route=self.route,
            source=self.source,
            airline="IndiGo",
            price=Decimal('4500.00'),
            currency='INR',
            departure_date='2026-12-01',
            cabin_class='Economy',
        )
        self.assertEqual(str(obs), f"IndiGo DEL→BOM — ₹4500.00 on 2026-12-01")


class ViewTests(TestCase):
    """Tests for views."""

    def setUp(self):
        from airports.models import Airport
        self.client = Client()
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.source = DataSource.objects.create(name="Test Source", source_type='csv', is_active=True)

    def test_fare_history_GET(self):
        """Fare history view returns 200."""
        response = self.client.get('/fares/history/')
        self.assertEqual(response.status_code, 200)

    def test_csv_import_GET(self):
        """CSV import page returns 200."""
        response = self.client.get('/fares/import/')
        self.assertEqual(response.status_code, 200)


class IntegrationTests(TestCase):
    """Integration tests end-to-end flows."""

    def test_full_import_flow(self):
        """Test complete CSV import flow."""
        # Create a source
        source = DataSource.objects.create(name="Test Source", source_type='csv', is_active=True)

        # Create route
        from airports.models import Airport
        origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        route = Route.objects.create(origin=origin, destination=destination, weight=0.125)

        # Prepare CSV
        csv_content = "route_origin,route_destination,airline,price,currency,departure_date,cabin_class,stops\nDEL,BOM,IndiGo,4500.00,INR,2026-12-01,Economy,0\n"
        file = SimpleUploadedFile("test.csv", csv_content.encode())

        # Import CSV
        response = self.client.post('/fares/import/', {
            'csv_file': file,
            'source': source.pk,
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertGreater(FareObservation.objects.count(), 0)