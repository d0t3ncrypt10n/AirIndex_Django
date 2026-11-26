"""
Fares app URL patterns.
Handles fare history, CSV import, and manual collection trigger.

Syllabus alignment: Unit II — Views and URLs.
"""

from django.urls import path

from . import views

app_name = 'fares'

urlpatterns = [
    path('history/', views.fare_history, name='fare-history'),
    path('import/', views.csv_import, name='csv-import'),
    path('collect/', views.collect_airfares, name='collect'),
]
