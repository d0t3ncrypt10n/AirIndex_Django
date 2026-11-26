"""
Airports app forms.

RouteForm — ModelForm for creating/editing routes with clean validation.

Syllabus alignment: Unit IV — Forms in Django.
"""

from django import forms
from django.core.exceptions import ValidationError

from .models import Route


class RouteForm(forms.ModelForm):
    """
    Form for creating and updating Route instances.

    Validation rules:
        - Origin and destination must be different airports.
        - Weight must be a non-negative number.
        - (origin, destination) pair must be unique (enforced at DB level;
          reported here as a form error for a friendly UX).
    """

    class Meta:
        model = Route
        fields = ['origin', 'destination', 'is_active', 'weight']
        widgets = {
            'origin': forms.Select(attrs={'class': 'form-control'}),
            'destination': forms.Select(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'weight': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'step': '0.000001',
                    'min': '0',
                    'placeholder': 'e.g. 0.125',
                }
            ),
        }
        help_texts = {
            'weight': 'Route weight for index calculation. '
                      'Active route weights should sum to 1.',
        }

    def clean(self):
        cleaned = super().clean()
        origin = cleaned.get('origin')
        destination = cleaned.get('destination')

        if origin and destination and origin.pk == destination.pk:
            raise ValidationError(
                'Origin and destination airports must be different.'
            )
        return cleaned

    def clean_weight(self):
        weight = self.cleaned_data.get('weight')
        if weight is not None and weight < 0:
            raise ValidationError('Weight must be a positive number.')
        return weight

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Enforce the unique_together constraint at form level with a
        # friendly message instead of an IntegrityError.
        if (
            not self.instance.pk
            and Route.objects.filter(
                origin=instance.origin,
                destination=instance.destination,
            ).exists()
        ):
            raise ValidationError(
                'A route from %(origin)s to %(destination)s already exists.',
                params={
                    'origin': instance.origin.iata_code,
                    'destination': instance.destination.iata_code,
                },
            )
        if commit:
            instance.save()
        return instance
