"""
Management command: seed_airports

Seeds the database with major Indian airports and common domestic routes.
Run with: python manage.py seed_airports

Syllabus alignment: Unit I — manage.py commands, Unit V — ORM create operations.
"""

from decimal import Decimal
from django.core.management.base import BaseCommand
from airports.models import Airport, Route


# 10 major Indian airports
AIRPORTS = [
    {'name': 'Indira Gandhi International Airport', 'city': 'New Delhi', 'iata_code': 'DEL'},
    {'name': 'Chhatrapati Shivaji Maharaj International Airport', 'city': 'Mumbai', 'iata_code': 'BOM'},
    {'name': 'Kempegowda International Airport', 'city': 'Bengaluru', 'iata_code': 'BLR'},
    {'name': 'Rajiv Gandhi International Airport', 'city': 'Hyderabad', 'iata_code': 'HYD'},
    {'name': 'Chennai International Airport', 'city': 'Chennai', 'iata_code': 'MAA'},
    {'name': 'Netaji Subhas Chandra Bose International Airport', 'city': 'Kolkata', 'iata_code': 'CCU'},
    {'name': 'Sardar Vallabhbhai Patel International Airport', 'city': 'Ahmedabad', 'iata_code': 'AMD'},
    {'name': 'Cochin International Airport', 'city': 'Kochi', 'iata_code': 'COK'},
    {'name': 'Dabolim Airport', 'city': 'Goa', 'iata_code': 'GOI'},
    {'name': 'Jay Prakash Narayan International Airport', 'city': 'Patna', 'iata_code': 'PAT'},
]

# 8 popular domestic routes with equal weights (1/8 = 0.125)
ROUTES = [
    ('DEL', 'BOM'),  # Delhi → Mumbai
    ('BOM', 'DEL'),  # Mumbai → Delhi
    ('DEL', 'BLR'),  # Delhi → Bengaluru
    ('BLR', 'DEL'),  # Bengaluru → Delhi
    ('BOM', 'BLR'),  # Mumbai → Bengaluru
    ('DEL', 'HYD'),  # Delhi → Hyderabad
    ('DEL', 'CCU'),  # Delhi → Kolkata
    ('BOM', 'MAA'),  # Mumbai → Chennai
]


class Command(BaseCommand):
    help = 'Seed the database with major Indian airports and domestic routes.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing airports and routes before seeding.',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing routes...')
            Route.objects.all().delete()
            self.stdout.write('Clearing existing airports...')
            Airport.objects.all().delete()

        # Seed airports
        airports_created = 0
        for airport_data in AIRPORTS:
            airport, created = Airport.objects.get_or_create(
                iata_code=airport_data['iata_code'],
                defaults={
                    'name': airport_data['name'],
                    'city': airport_data['city'],
                }
            )
            if created:
                airports_created += 1
                self.stdout.write(f'  Created: {airport}')
            else:
                self.stdout.write(f'  Exists:  {airport}')

        self.stdout.write(
            self.style.SUCCESS(f'\nAirports: {airports_created} created, '
                               f'{len(AIRPORTS) - airports_created} already existed.')
        )

        # Seed routes with equal weights
        num_routes = len(ROUTES)
        equal_weight = Decimal('1') / Decimal(str(num_routes))

        routes_created = 0
        for origin_code, dest_code in ROUTES:
            origin = Airport.objects.get(iata_code=origin_code)
            destination = Airport.objects.get(iata_code=dest_code)

            route, created = Route.objects.get_or_create(
                origin=origin,
                destination=destination,
                defaults={
                    'is_active': True,
                    'weight': equal_weight,
                }
            )
            if created:
                routes_created += 1
                self.stdout.write(f'  Created: {route} (weight={equal_weight})')
            else:
                self.stdout.write(f'  Exists:  {route}')

        self.stdout.write(
            self.style.SUCCESS(f'\nRoutes: {routes_created} created, '
                               f'{num_routes - routes_created} already existed.')
        )

        # Summary
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSeed complete! '
                f'{Airport.objects.count()} airports, '
                f'{Route.objects.count()} routes in database.'
            )
        )
