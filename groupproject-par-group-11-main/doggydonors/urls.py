"""
URL configuration for doggydonors project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from core import views
from django.http import HttpResponse

def clinic_dashboard_stub(request):
    return HttpResponse("Clinic dashboard — coming soon.")

urlpatterns = [
    path('admin/', admin.site.urls),
    # Dog owner registration
    path('register/dog-owner/', views.register_dog_owner, name='register_dog_owner'),
    # Vet clinic registration
    path('register/vet-clinic/', views.register_vet_clinic, name='register_vet_clinic'),
    # Clinic dashboard
    path('clinic/dashboard/', clinic_dashboard_stub, name='clinic_dashboard'),# TEMPORARY: Replace with actual clinic dashboard view # pyright: ignore[reportUndefinedVariable]
    # Assign staff permissions
    path('assign-staff-permissions/', views.assign_staff_permissions, name='assign_staff_permissions'),
    # Edit staff permission
    path('assign-staff-permissions/<int:permission_id>/', views.assign_staff_permissions, name='edit_staff_permission'),
    # Delete staff permission
    path('assign-staff-permissions/<int:permission_id>/delete/', views.delete_staff_permission, name='delete_staff_permission'),
    # Manage eligibility policy
    path('manage-eligibility-policy/', views.manage_eligibility_policy, name='manage_eligibility_policy'),
    # Update an existing eligibility policy
    path('manage-eligibility-policy/<int:policy_id>/', views.manage_eligibility_policy, name='edit_eligibility_policy'),
    # Delete an eligibility policy
    path('manage-eligibility-policy/<int:policy_id>/delete/', views.delete_eligibility_policy, name='delete_eligibility_policy'),
    # Public page showing all eligibility policies
    path('eligibility-requirements/', views.eligibility_requirements, name='eligibility_requirements'),
]

