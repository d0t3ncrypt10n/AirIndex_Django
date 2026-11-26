"""
Airports app views.

Handles route listing, creation, and detail views.

Syllabus alignment: Unit II — Views and URLs.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Airport, Route
from .forms import RouteForm


# ---------------------------------------------------------------------------
# Route list view
# ---------------------------------------------------------------------------
def route_list(request):
    """
    GET /airports/routes/

    Lists all routes with optional filtering:
      - ?origin=DEL        filter by origin IATA code
      - ?destination=BOM   filter by destination IATA code
      - ?is_active=1       filter by active flag

    Uses select_related to fetch origin/destination airports in one query.
    """
    routes = Route.objects.select_related('origin', 'destination').all()

    origin_code = request.GET.get('origin')
    if origin_code:
        routes = routes.filter(origin__iata_code__iexact=origin_code)

    destination_code = request.GET.get('destination')
    if destination_code:
        routes = routes.filter(destination__iata_code__iexact=destination_code)

    is_active = request.GET.get('is_active')
    if is_active is not None:
        routes = routes.filter(is_active=(is_active.lower() in ('1', 'true', 'yes')))

    context = {
        'page_title': 'Routes — AIRINDEX INDIA',
        'routes': routes,
        'airports': Airport.objects.order_by('iata_code'),
        'filters': {
            'origin': origin_code or '',
            'destination': destination_code or '',
            'is_active': is_active or '',
        },
    }
    return render(request, 'airports/route_list.html', context)


# ---------------------------------------------------------------------------
# Route detail view
# ---------------------------------------------------------------------------
def route_detail(request, pk):
    """
    GET /airports/routes/<int:pk>/

    Displays a single route and its latest fare observations.
    """
    route = get_object_or_404(
        Route.objects.select_related('origin', 'destination'),
        pk=pk,
    )
    latest_observations = route.fare_observations.select_related('source')[:10]

    context = {
        'page_title': f'Route {route.origin.iata_code} → {route.destination.iata_code}',
        'route': route,
        'latest_observations': latest_observations,
    }
    return render(request, 'airports/route_detail.html', context)


# ---------------------------------------------------------------------------
# Route add view
# ---------------------------------------------------------------------------
@require_http_methods(['GET', 'POST'])
@login_required
def route_add(request):
    """
    GET /airports/routes/add/   — show the add-route form
    POST /airports/routes/add/  — create a new route

    Protected: only authenticated users can create routes.
    Uses RouteForm (ModelForm) for validation and error display.
    Follows the POST-Redirect-GET pattern after successful submission.
    """
    airports = Airport.objects.order_by('iata_code')

    if request.method == 'POST':
        form = RouteForm(request.POST)
        if form.is_valid():
            route = form.save()
            messages.success(
                request,
                f'Route {route.origin.iata_code} → {route.destination.iata_code} created.'
            )
            return redirect('airports:route-detail', pk=route.pk)
    else:
        form = RouteForm()

    context = {
        'page_title': 'Add Route',
        'airports': airports,
        'form': form,
    }
    return render(request, 'airports/route_add.html', context)
