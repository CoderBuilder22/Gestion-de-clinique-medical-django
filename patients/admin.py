
from django.contrib import admin
from django.contrib.auth.models import User

from .models import Patient
from .forms import PatientRegistrationForm
from core.models import UserProfile


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = (
        'patient_id',
        'first_name',
        'last_name',
        'age',
        'phone'
    )

    search_fields = (
        'first_name',
        'last_name',
        'phone'
    )

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs['form'] = PatientRegistrationForm

        return super().get_form(request, obj, **kwargs)

    def save_model(self, request, obj, form, change):

        super().save_model(request, obj, form, change)

        if not change:

            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=obj.first_name,
                last_name=obj.last_name
            )

            profile, created = UserProfile.objects.get_or_create(
                user=user
            )

            profile.role = 'patient'
            profile.patient = obj
            profile.save()


    
    def delete_model(self, request, obj):
        profile = getattr(obj, 'user_profile', None)

        if profile:
            profile.user.delete()

        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        for patient in queryset:
            profile = getattr(patient, 'user_profile', None)

            if profile:
                profile.user.delete()

        super().delete_queryset(request, queryset)
