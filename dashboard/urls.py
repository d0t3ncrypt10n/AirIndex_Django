"""
Dashboard app URL patterns.
Handles the main dashboard page (root URL) and sub-pages.

Syllabus alignment: Unit II — Views and URLs (Phase 4);
expanded in Phase 5 (templates) and Phase 10 (dashboard charts).
"""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_view, name='index'),
    path('analytics/', views.dashboard_analytics, name='analytics'),
    path('route-analysis/', views.dashboard_route_analysis, name='route-analysis'),
    path('airline-comparison/', views.dashboard_airline_comparison, name='airline-comparison'),
]
