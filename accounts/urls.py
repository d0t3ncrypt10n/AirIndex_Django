"""
Accounts app URL patterns.
Handles user registration, login, logout, and profile views.

Syllabus alignment: Unit VI — Cookies, Sessions and Authentication.
"""

from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('theme/', views.set_theme, name='set-theme'),
    path('last-route/', views.set_last_route, name='set-last-route'),
]
