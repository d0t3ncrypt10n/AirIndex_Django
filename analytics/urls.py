"""
Analytics app URL patterns.
Handles index pages, airline comparison, and JSON API endpoints for chart data.

Syllabus alignment: Unit II — Views and URLs.
"""

from django.urls import path

from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_index, name='index'),
    path('index/', views.index_info, name='index-info'),
    path('airline-comparison/', views.airline_comparison, name='airline-comparison'),
    path('api/index/', views.api_index, name='api-index'),
    path('api/routes/', views.api_routes, name='api-routes'),
    path('api/trends/', views.api_trends, name='api-trends'),
]