"""
AIRINDEX INDIA — Root URL Configuration

Routes requests to the five Django apps:
- accounts:  /accounts/  (auth, registration, profile)
- airports:  /airports/  (airport and route management)
- fares:     /fares/     (fare observations, CSV import, collection)
- analytics: /analytics/ (index data, trends, comparisons)
- dashboard: /           (main dashboard pages)
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('airports/', include('airports.urls')),
    path('fares/', include('fares.urls')),
    path('analytics/', include('analytics.urls')),
    path('', include('dashboard.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
