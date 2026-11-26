"""
Accounts app views.

Handles user registration, login, logout, and profile views.

Syllabus alignment: Unit VI — Cookies, Sessions and Authentication;
Unit IV — Forms in Django.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.http import HttpResponseRedirect

from .forms import RegistrationForm


class CustomLoginView(LoginView):
    """
    Login view using Django's built-in LoginView.
    Renders accounts/login.html and redirects to '/' on success.
    """
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.request.session.get('next', '/')

    def form_valid(self, form):
        messages.success(self.request, 'Welcome back, %s!' % form.get_user().username)
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Invalid username or password.')
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    """
    Logout view. Logs the user out and redirects to login with a message.
    """
    next_page = reverse_lazy('accounts:login')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'You have been logged out.')
        return super().dispatch(request, *args, **kwargs)


@require_http_methods(['GET', 'POST'])
def register(request):
    """
    GET /accounts/register/   — show registration form
    POST /accounts/register/  — create a new user account

    Uses RegistrationForm (UserCreationForm subclass) with CSRF protection.
    On success, logs the user in automatically and redirects to dashboard.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(
                request,
                'Account created for %s! You are now logged in.' % user.username
            )
            return redirect('dashboard:index')
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form, 'page_title': 'Register — AIRINDEX INDIA'})


@login_required
def profile(request):
    """
    GET /accounts/profile/

    Displays the signed-in user's profile info and session preferences.
    """
    # Session-based preferences: last selected route, dashboard filters
    last_route = request.session.get('last_selected_route', '—')
    dashboard_theme = request.COOKIES.get('dashboard_theme', 'light')

    context = {
        'page_title': 'Profile — AIRINDEX INDIA',
        'user_profile': request.user,
        'last_route': last_route,
        'dashboard_theme': dashboard_theme,
    }
    return render(request, 'accounts/profile.html', context)


@require_http_methods(['POST'])
@login_required
def set_theme(request):
    """
    POST /accounts/theme/

    Sets a dashboard theme cookie (light/dark) — non-sensitive preference.
    """
    theme = request.POST.get('theme', 'light')
    if theme not in ('light', 'dark'):
        theme = 'light'
    response = HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
    response.set_cookie('dashboard_theme', theme, max_age=60 * 60 * 24 * 30)  # 30 days
    messages.success(request, 'Theme set to %s.' % theme)
    return response


@require_http_methods(['POST'])
@login_required
def set_last_route(request):
    """
    POST /accounts/last-route/

    Stores the last selected route in the session (server-side preference).
    """
    route_id = request.POST.get('route_id')
    if route_id:
        request.session['last_selected_route'] = route_id
        request.session.modified = True
        messages.success(request, 'Last route saved to your session.')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
