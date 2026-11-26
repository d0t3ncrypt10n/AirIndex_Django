"""
Airports app URL patterns.
Handles route listing, creation, and detail views.

Syllabus alignment: Unit II — Views and URLs.
"""

from django.urls import path

from . import views

app_name = 'airports'

urlpatterns = [
    path('routes/', views.route_list, name='route-list'),
    path('routes/add/', views.route_add, name='route-add'),
    path('routes/<int:pk>/', views.route_detail, name='route-detail'),
]
