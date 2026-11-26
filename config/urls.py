"""
AIRINDEX INDIA — Root URL Configuration

Routes requests to the five Django apps:
- accounts:  /accounts/  (auth, registration, profile)
- airports:  /airports/  (airport and route management)
- fares:     /fares/     (fare observations, CSV import, collection)
- analytics: /analytics/ (index data, trends, comparisons)
- dashboard: /           (main dashboard index)
- dashboard sub-pages: /dashboard/analytics/, /dashboard/route-analysis/, /dashboard/airline-comparison/
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render

from dashboard import views as dashboard_views


def handler404(request, exception):
    """Custom 404 page — rendered when a URL is not found."""
    return render(request, '404.html', status=404)


def handler500(request):
    """Custom 500 page — rendered on server errors."""
    return render(request, '500.html', status=500)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('airports/', include('airports.urls')),
    path('fares/', include('fares.urls')),
    path('analytics/', include('analytics.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('', dashboard_views.dashboard_view, name='index'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
