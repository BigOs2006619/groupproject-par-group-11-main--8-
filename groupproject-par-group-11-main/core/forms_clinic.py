from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator
from .models import User, VeterinaryClinic

password_Validator = RegexValidator(
    regex=r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$',
    message=(
        'Password must be at least 8 characters and include an uppercase letter, '
        'a lowercase letter, a number, and a special character (@$!%*?&).'
    ),
)

phone_or_email_Validator = RegexValidator(
    regex=r'^(0[2-478]\d{8}|[^\s@]+@[^\s@]+\.[^\s@]+)$',
    message=(
        'Enter a valid Australian phone number (e.g. 0412345678 or 0298765432) '
        'or a valid email address.'
    ),
)


class VetClinicRegistrationForm(UserCreationForm):

    clinic_name = forms.CharField(
        min_length=2,
        max_length=100,
        widget=forms.TextInput(attrs={
            'id': 'clinic-name',
            'placeholder': 'Enter clinic name',
        }),
    )

    clinic_contact_details = forms.CharField(
        max_length=100,
        validators=[phone_or_email_Validator],
        widget=forms.TextInput(attrs={
            'id': 'clinic-contact',
            'placeholder': 'e.g. 0298765432 or contact@clinic.com.au',
        }),
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'id': 'email',
            'placeholder': 'clinic@example.com',
        }),
    )

    password1 = forms.CharField(
        label='Password',
        validators=[password_Validator],
        widget=forms.PasswordInput(attrs={
            'id': 'password',
            'placeholder': 'Create a strong password',
        }),
    )

    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'id': 'confirm-password',
            'placeholder': 'Re-enter your password',
        }),
    )

    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email address already exists.'
            )
        return email

    def clean_clinic_name(self):
        return self.cleaned_data['clinic_name'].strip()

    def clean_clinic_contact_details(self):
        return self.cleaned_data['clinic_contact_details'].strip()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'vet_clinic'
        user.first_name = self.cleaned_data['clinic_name']
        if commit:
            user.save()
            VeterinaryClinic.objects.create(
                user=user,
                clinic_name=self.cleaned_data['clinic_name'],
                clinic_contact_details=self.cleaned_data['clinic_contact_details'],
            )
        return user
    