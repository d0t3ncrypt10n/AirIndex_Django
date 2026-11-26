"""
Dashboard app URL patterns.
Handles the main dashboard page (root URL).
"""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_view, name='index'),
]
