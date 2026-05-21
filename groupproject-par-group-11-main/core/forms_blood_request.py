from django import forms
from django.utils import timezone
from .models import BloodDonationRequest


class BloodDonationRequestForm(forms.ModelForm):
    """
    Form for authenticated vet clinics to submit blood donation requests.
    Clinic name and contact details are preloaded from the clinic's account
    and displayed as read-only — they are NOT submitted by the form (they
    come from request.user.veterinaryclinic in the view).
    """

    class Meta:
        model = BloodDonationRequest
        fields = [
            'required_blood_type',
            'quantity_required',
            'urgency_level',
            'required_date',
            'additional_clinical_notes',
        ]
        widgets = {
            'required_blood_type': forms.Select(attrs={
                'id': 'required-blood-type',
            }),
            'quantity_required': forms.NumberInput(attrs={
                'id': 'quantity-required',
                'placeholder': 'Enter quantity (1–10)',
                'min': 1,
                'max': 10,
            }),
            'urgency_level': forms.Select(attrs={
                'id': 'urgency-level',
            }),
            'required_date': forms.DateInput(attrs={
                'id': 'required-date',
                'type': 'date',
            }),
            'additional_clinical_notes': forms.Textarea(attrs={
                'id': 'additional-notes',
                'placeholder': 'Optional clinical notes (max 500 characters)',
                'maxlength': 500,
                'rows': 4,
            }),
        }

    # ── Server-side validation ─────────────────────────────────────────────

    def clean_quantity_required(self):
        qty = self.cleaned_data.get('quantity_required')
        if qty is None:
            raise forms.ValidationError('Quantity is required.')
        if qty < 1 or qty > 10:
            raise forms.ValidationError('Quantity must be between 1 and 10 units.')
        return qty

    def clean_urgency_level(self):
        urgency = self.cleaned_data.get('urgency_level')
        if not urgency:
            raise forms.ValidationError('Urgency level is required. Please select Routine or Emergency.')
        return urgency

    def clean_required_date(self):
        date = self.cleaned_data.get('required_date')
        if date is None:
            raise forms.ValidationError('Required date is required.')
        if date < timezone.now().date():
            raise forms.ValidationError('Required date must be today or a future date.')
        return date

    def clean_additional_clinical_notes(self):
        notes = self.cleaned_data.get('additional_clinical_notes', '')
        if len(notes) > 500:
            raise forms.ValidationError('Notes cannot exceed 500 characters.')
        return notes
    