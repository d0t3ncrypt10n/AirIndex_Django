"""
Tests for the airports app.

Syllabus alignment: Unit V — Models, Migrations, ORM and Django Admin; Unit IV — Forms.
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Airport, Route
from .forms import RouteForm


class AirportModelTest(TestCase):
    """Tests for the Airport model."""

    def test_iata_code_valid(self):
        """IATA codes must be 3 uppercase letters."""
        airport = Airport.objects.create(
            name="Test Airport",
            city="Test City",
            iata_code="ABC",
        )
        self.assertEqual(str(airport), f"{airport.city} ({airport.iata_code})")

    def test_iata_code_invalid(self):
        """IATA code must be exactly 3 uppercase letters."""
        with self.assertRaises(ValidationError):
            Airport.objects.create(
                name="Test",
                city="City",
                iata_code="AB",  # Only 2 letters
            )

    def test_iata_code_unique(self):
        """IATA code must be unique."""
        Airport.objects.create(
            name="Test Airport 1",
            city="City A",
            iata_code="DEL",
        )
        with self.assertRaises(Exception):
            Airport.objects.create(
                name="Test Airport 2",
                city="City B",
                iata_code="DEL",  # Duplicate
            )


class RouteModelTest(TestCase):
    """Tests for the Route model."""

    def setUp(self):
        self.origin = Airport.objects.create(
            name="Test Airport",
            city="Test City",
            iata_code="DEL",
        )
        self.destination = Airport.objects.create(
            name="Test Airport 2",
            city="Test City 2",
            iata_code="BOM",
        )

    def test_route_creation(self):
        """Route can be created with valid origin/destination."""
        route = Route.objects.create(
            origin=self.origin,
            destination=self.destination,
            weight=0.125,
        )
        self.assertEqual(str(route), f"{self.origin.iata_code} → {self.destination.iata_code}")

    def test_origin_same_as_destination(self):
        """Route cannot have same origin and destination."""
        with self.assertRaises(ValidationError):
            Route.objects.create(
                origin=self.origin,
                destination=self.origin,
                weight=0.125,
            )

    def test_unique_together(self):
        """Cannot create duplicate origin-destination pair."""
        Route.objects.create(
            origin=self.origin,
            destination=self.destination,
            weight=0.125,
        )
        with self.assertRaises(Exception):
            Route.objects.create(
                origin=self.origin,
                destination=self.destination,
                weight=0.25,
            )


class RouteFormTest(TestCase):
    """Tests for RouteForm."""

    def setUp(self):
        self.origin = Airport.objects.create(
            name="Test Airport",
            city="Test City",
            iata_code="DEL",
        )
        self.destination = Airport.objects.create(
            name="Test Airport 2",
            city="Test City 2",
            iata_code="BOM",
        )

    def test_form_valid(self):
        """Form with valid data."""
        form = RouteForm(data={
            'origin': self.origin.pk,
            'destination': self.destination.pk,
            'weight': '0.125',
        })
        self.assertTrue(form.is_valid())

    def test_form_origin_eq_destination(self):
        """Form rejects origin == destination."""
        form = RouteForm(data={
            'origin': self.origin.pk,
            'destination': self.origin.pk,
            'weight': '0.125',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('origin', form.errors)


class AirportViewTest(TestCase):
    """Tests for airport views."""

    def setUp(self):
        self.client = Client()
        self.origin = Airport.objects.create(
            name="Test Airport",
            city="Test City",
            iata_code="DEL",
        )
        self.destination = Airport.objects.create(
            name="Test Airport 2",
            city="Test City 2",
            iata_code="BOM",
        )
        Route.objects.create(
            origin=self.origin,
            destination=self.destination,
            weight=0.125,
        )

    def test_route_list_GET(self):
        """Route list view returns 200."""
        response = self.client.get('/airports/routes/')
        self.assertEqual(response.status_code, 200)

    def test_route_list_with_origin_filter(self):
        """Route list filter by origin works."""
        response = self.client.get('/airports/routes/?origin=DEL')
        self.assertEqual(response.status_code, 200)

    def test_route_detail_GET(self):
        """Route detail view returns 200."""
        response = self.client.get('/airports/routes/1/')
        self.assertEqual(response.status_code, 200)


class RouteViewTest(TestCase):
    """Tests for route views."""

    def setUp(self):
        self.client = Client()
        self.origin = Airport.objects.create(
            name="Test Airport",
            city="Test City",
            iata_code="DEL",
        )
        self.destination = Airport.objects.create(
            name="Test Airport 2",
            city="Test City 2",
            iata_code="BOM",
        )
        self.route = Route.objects.create(
            origin=self.origin,
            destination=self.destination,
            weight=0.125,
        )

    def test_route_add_GET(self):
        """Route add page returns 200."""
        response = self.client.get('/airports/routes/add/')
        self.assertEqual(response.status_code, 200)

    def test_route_add_POST_valid(self):
        """Route add POST with valid data creates route."""
        response = self.client.post(
            '/airports/routes/add/',
            {
                'origin': self.origin.pk,
                'destination': self.destination.pk,
                'is_active': 'on',
                'weight': '0.125',
            }
        )
        self.assertEqual(response.status_code, 302)  # Redirect after POST
        self.assertEqual(Route.objects.count(), 1)

    def test_route_add_POST_invalid(self):
        """Route add POST with invalid data re-renders form."""
        response = self.client.post(
            '/airports/routes/add/',
            {
                'origin': self.origin.pk,
                'destination': self.origin.pk,  # Same airport
                'is_active': 'on',
                'weight': '0.125',
            }
        )
        self.assertContains(response, 'Origin and destination must be different')


class AirportsTests(TestCase):
    """Comprehensive airports app tests."""

    def test_models_and_forms(self):
        """Test models and forms work together."""
        origin = Airport.objects.create(name="Origin", city="City", iata_code="DEL")
        destination = Airport.objects.create(name="Destination", city="City", iata_code="BOM")
        route = Route.objects.create(origin=origin, destination=destination, weight=0.125)
        form = RouteForm(data={'origin': origin.pk, 'destination': destination.pk, 'weight': '0.125'})
        self.assertTrue(form.is_valid())
        self.assertEqual(Route.objects.count(), 1)