"""
Tests for the analytics app.

Syllabus alignment: Unit V — Models, Migrations, ORM and Django Admin; Unit III — Templates, Debugging and Testing.
"""

from django.test import TestCase
from django.urls import reverse
from decimal import Decimal
from .models import IndexBase, RouteIndex, AirfareIndex, FareObservation
from airports.models import Route


class IndexBaseModelTest(TestCase):
    """Tests for IndexBase model."""

    def test_indexbase_creation(self):
        """IndexBase can be created with valid data."""
        ib = IndexBase.objects.create(
            name="AIRINDEX v1.0",
            base_period_start='2026-01-01',
            base_period_end='2026-12-31',
            methodology_version='1.0',
        )
        self.assertEqual(str(ib), f"{ib.name} (v{ib.methodology_version})")


class RouteIndexModelTest(TestCase):
    """Tests for RouteIndex model."""

    def setUp(self):
        from airports.models import Airport
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.ib = IndexBase.objects.create(
            name="AIRINDEX v1.0",
            base_period_start='2026-01-01',
            base_period_end='2026-12-31',
            methodology_version='1.0',
        )

    def test_routeindex_creation(self):
        """RouteIndex can be created."""
        ri = RouteIndex.objects.create(
            route=self.route,
            index_base=self.ib,
            index_date='2026-06-01',
            index_value=105.50,
            observation_count=10,
            avg_fare=Decimal('5000.00'),
        )
        self.assertEqual(str(ri), f"{self.route} — {ri.index_date}: {ri.index_value}")


class AirfareIndexModelTest(TestCase):
    """Tests for AirfareIndex model."""

    def setUp(self):
        from airports.models import Airport
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.ib = IndexBase.objects.create(
            name="AIRINDEX v1.0",
            base_period_start='2026-01-01',
            base_period_end='2026-12-31',
            methodology_version='1.0',
        )

    def test_airfareindex_creation(self):
        """AirfareIndex can be created."""
        ai = AirfareIndex.objects.create(
            index_base=self.ib,
            index_date='2026-06-01',
            index_value=110.75,
            percentage_change=+5.0000,
            routes_included=1,
            total_observations=10,
        )
        self.assertEqual(str(ai), f"AIRINDEX 2026-06-01: 110.75 (+5.0%)")


class ViewTests(TestCase):
    """Tests for analytics views."""

    def setUp(self):
        from airports.models import Airport
        self.client = Client()
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.ib = IndexBase.objects.create(
            name="AIRINDEX v1.0",
            base_period_start='2026-01-01',
            base_period_end='2026-12-31',
            methodology_version='1.0',
        )
        # Create some fare observations
        FareObservation.objects.create(
            route=self.route,
            airline="IndiGo",
            price=Decimal('4500.00'),
            currency='INR',
            departure_date='2026-06-01',
            cabin_class='Economy',
        )

    def test_analytics_index_GET(self):
        """Analytics index view returns 200."""
        response = self.client.get('/analytics/')
        self.assertEqual(response.status_code, 200)

    def test_api_index_endpoint(self):
        """API index endpoint returns JSON."""
        response = self.client.get('/analytics/api/index/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'results')


class TrendAnalysisTests(TestCase):
    """Tests for trend analysis."""

    def setUp(self):
        from airports.models import Airport
        self.client = Client()
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)
        self.ib = IndexBase.objects.create(
            name="AIRINDEX v1.0",
            base_period_start='2026-01-01',
            base_period_end='2026-12-31',
            methodology_version='1.0',
        )

    def test_compute_trend_points(self):
        """Trend points computation returns valid data."""
        from analytics.services.trend_analyzer import compute_trend_points
        points = compute_trend_points(index_base=self.ib, months=3)
        self.assertIsInstance(points, list)


class RoutePriceSummaryTests(TestCase):
    """Tests for price summary."""

    def setUp(self):
        from airports.models import Airport
        self.client = Client()
        self.origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        self.destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        self.route = Route.objects.create(origin=self.origin, destination=self.destination, weight=0.125)

    def test_route_price_summary(self):
        """Route price summary returns valid data."""
        from analytics.services.price_analyzer import route_price_summary
        summary = route_price_summary(route=self.route)
        self.assertIn('avg_fare', summary)
        self.assertIn('total_observations', summary)


class IntegrationTests(TestCase):
    """Integration tests end-to-end flows."""

    def test_full_cycle(self):
        """Test full data cycle: create base, calculate index."""
        from airports.models import Airport
        from analytics.services.index_calculator import calculate_index

        origin = Airport.objects.create(name="Test", city="City", iata_code="DEL")
        destination = Airport.objects.create(name="Test 2", city="City 2", iata_code="BOM")
        route = Route.objects.create(origin=origin, destination=destination, weight=0.125)

        # Create some fare observations
        from .models import FareObservation
        from decimal import Decimal
        obs = FareObservation.objects.create(
            route=route,
            airline="IndiGo",
            price=Decimal('4500.00'),
            currency='INR',
            departure_date='2026-06-01',
            cabin_class='Economy',
        )

        # Calculate index
        ib = type('obj', (object,), {'base_period_start': '2026-01-01', 'base_period_end': '2026-12-31'})()
        result = calculate_index(index_base=ib)
        self.assertIsNotNone(result)