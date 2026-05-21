from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps
from .forms import DogOwnerRegistrationForm, EligibilityPolicyForm, StaffPermissionForm
from .models import EligibilityPolicy, StaffPermission, User
from .forms_clinic import VetClinicRegistrationForm
from .forms_blood_request import BloodDonationRequestForm

# Decorator for restricting access to staff members with different permissions
# requires_staff_permission('manage_donor_registrations')
def requires_staff_permission(permission_field):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Redirect unauthenticated users to login
            if not request.user.is_authenticated:
                return redirect('/login/')
            try:
                perm = request.user.staffpermission
                # Block staff who don't have the required permission flag
                if not getattr(perm, permission_field):
                    messages.error(request, 'You do not have permission to access this function.')
                    return redirect('/dashboard/')
            except StaffPermission.DoesNotExist:
                # Block staff with no StaffPermission record at all
                messages.error(request, 'You do not have permission to access this function.')
                return redirect('/dashboard/')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# View for the Assign Staff Permissions page
# For editing and assigning permissions, admin only
def assign_staff_permissions(request, permission_id=None):
    if not request.user.is_authenticated:
        messages.error(request, 'You do not have access to this page. Please log in.')
        return redirect('/admin/login/')

    if request.user.role != 'admin':
        messages.error(request, 'You are not authorised to manage staff permissions.')
        return redirect('/dashboard/')

    # Load existing record if editing
    permission = StaffPermission.objects.get(pk=permission_id) if permission_id else None

    if request.method == 'POST':
        user_id = request.POST.get('user')
        try:
            selected_user = User.objects.get(pk=user_id)
            obj, _ = StaffPermission.objects.get_or_create(user=selected_user)
            form = StaffPermissionForm(request.POST, instance=obj)
        except User.DoesNotExist:
            form = StaffPermissionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Permissions saved successfully.')
            return redirect('/assign-staff-permissions/')
    else:
        form = StaffPermissionForm(instance=permission)

    permissions = StaffPermission.objects.select_related('user').all()
    return render(request, 'core/assign-staff-permissions.html', {'form': form, 'permission': permission, 'permissions': permissions})


# Delete a StaffPermission record — admin only
def delete_staff_permission(request, permission_id):
    if not request.user.is_authenticated:
        messages.error(request, 'You do not have access to this page. Please log in.')
        return redirect('/admin/login/')

    if request.user.role != 'admin':
        messages.error(request, 'You are not authorised to delete staff permissions.')
        return redirect('/dashboard/')

    if request.method == 'POST':
        StaffPermission.objects.filter(pk=permission_id).delete()
        messages.success(request, 'Staff permissions deleted successfully.')

    return redirect('/assign-staff-permissions/')


# Create or update a policy record
# Updated by is for admin users only
def manage_eligibility_policy(request, policy_id=None):
    # Redirect unauthenticated users to the login page
    if not request.user.is_authenticated:
        messages.error(request, 'You do not have access to this page. Please log in.')
        return redirect('/admin/login/')

    # Non-admin users are not allowed and redirected
    if request.user.role != 'admin':
        messages.error(request, 'You are not authorised to manage eligibility policies.')
        return redirect('/dashboard/')

    # Create/update policies
    if policy_id:
        policy = EligibilityPolicy.objects.get(pk=policy_id)
    else:
        policy = None

    if request.method == 'POST':
        form = EligibilityPolicyForm(request.POST, instance=policy)
        if form.is_valid():
            saved_policy = form.save(commit=False)
            saved_policy.updated_by = request.user
            saved_policy.save()
            messages.success(request, 'Policy saved successfully.')
            return redirect('/manage-eligibility-policy/')
    else:
        form = EligibilityPolicyForm(instance=policy)

    policies = EligibilityPolicy.objects.all().order_by('-updated_at')
    return render(request, 'core/manage_eligibility_policy.html', {'form': form, 'policy': policy, 'policies': policies})


# Delete an eligibility policy
def delete_eligibility_policy(request, policy_id):
    if not request.user.is_authenticated:
        messages.error(request, 'You do not have access to this page. Please log in.')
        return redirect('/admin/login/')

    if request.user.role != 'admin':
        messages.error(request, 'You are not authorised to delete eligibility policies.')
        return redirect('/dashboard/')

    if request.method == 'POST':
        policy = EligibilityPolicy.objects.get(pk=policy_id)
        policy.delete()
        messages.success(request, 'Policy deleted successfully.')

    return redirect('/manage-eligibility-policy/')


# Shows users all saved eligibility policies, anyone can see
def eligibility_requirements(request):
    policies = EligibilityPolicy.objects.all().order_by('-updated_at')
    return render(request, 'core/eligibility_requirements.html', {'policies': policies})


# Form submitted will be validated and post validation will be saved
# when form data is valid, it will save the user and log them in automatically
# redirects to the owner dashboard after successful registration
# failed submissions will show a blank form
def register_dog_owner(request):
    if request.method == 'POST':
        form = DogOwnerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome in!')
            return redirect('owner_dashboard')
    else:
        form = DogOwnerRegistrationForm()
    return render(request, 'core/register_dog_owner.html', {'form': form})


# Vet clinic self-registration
# Creates a User (role='vet_clinic') and a linked VeterinaryClinic record
def register_vet_clinic(request):
    if request.method == 'POST':
        form = VetClinicRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your clinic account has been created.')
            return redirect('clinic_dashboard')
    else:
        form = VetClinicRegistrationForm()
    return render(request, 'core/register_vet_clinic.html', {'form': form})


# Blood donation request — authenticated vet clinics only
# Clinic name and contact details are preloaded from the database
# On valid POST: saves BloodDonationRequest linked to the clinic
@login_required(login_url='/login/')
def blood_donation_request(request):
    # Block anyone who is not a vet clinic
    if request.user.role != 'vet_clinic':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('/dashboard/')

    # Get this clinic's record from the database
    try:
        clinic = request.user.veterinaryclinic
    except Exception:
        messages.error(request, 'No clinic account found for your user. Please contact support.')
        return redirect('/dashboard/')

    if request.method == 'POST':
        form = BloodDonationRequestForm(request.POST)
        if form.is_valid():
            donation_request = form.save(commit=False)
            donation_request.clinic = clinic
            donation_request.request_status = 'Pending'
            donation_request.save()
            messages.success(
                request,
                f'Blood donation request submitted successfully. '
                f'Urgency: {donation_request.urgency_level}.'
            )
            return redirect('clinic_dashboard')
    else:
        form = BloodDonationRequestForm()

    return render(request, 'core/blood_donation_request.html', {
        'form': form,
        'clinic': clinic,
    })