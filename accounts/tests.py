"""
Tests for the accounts app.

Syllabus alignment: Unit VI — Cookies, Sessions and Authentication; Unit IV — Forms in Django.
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from .models import UserProfile  # Assuming UserProfile exists or create simple tests
from .forms import RegistrationForm


class RegistrationFormTest(TestCase):
    """Tests for RegistrationForm."""

    def test_form_valid(self):
        """Form with valid data."""
        form = RegistrationForm(data={
            'username': 'testuser',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
        })
        self.assertTrue(form.is_valid())

    def test_form_invalid_password_mismatch(self):
        """Form with mismatched passwords."""
        form = RegistrationForm(data={
            'username': 'testuser',
            'password1': 'TestPass123!',
            'password2': 'DifferentPass!',
        })
        self.assertFalse(form.is_valid())

    def test_form_unique_email(self):
        """Form with existing email."""
        User.objects.create_user(username='existing', email='test@example.com', password='pass')
        form = RegistrationForm(data={
            'username': 'newuser',
            'email': 'test@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
        })
        self.assertFalse(form.is_valid())


class AccountsViewTest(TestCase):
    """Tests for accounts views."""

    def setUp(self):
        self.client = Client()

    def test_register_GET(self):
        """Registration page returns 200."""
        response = self.client.get('/accounts/register/')
        self.assertEqual(response.status_code, 200)

    def test_login_GET(self):
        """Login page returns 200."""
        response = self.client.get('/accounts/login/')
        self.assertEqual(response.status_code, 200)


class AccountsIntegrationTest(TestCase):
    """Integration tests for accounts flow."""

    def test_register_and_login(self):
        """Test complete registration and login flow."""
        # Register new user
        response = self.client.post('/accounts/register/', {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success

        # Try to access profile without login
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 302)  # Redirect to login

        # Login
        response = self.client.post('/accounts/login/', {
            'username': 'newuser',
            'password': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)

        # Access profile after login
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 200)