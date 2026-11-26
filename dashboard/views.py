"""
Dashboard views.
Renders the main landing page for AIRINDEX INDIA.
"""

from django.shortcuts import render


def dashboard_view(request):
    """
    Main dashboard page.
    Displays overview KPIs, index trends, and navigation.
    Template and context data will be expanded in Phase 5 & 10.
    """
    context = {
        'page_title': 'AIRINDEX INDIA — Airfare Intelligence Dashboard',
    }
    return render(request, 'dashboard/index.html', context)
