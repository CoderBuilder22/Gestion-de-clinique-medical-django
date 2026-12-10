
from django.contrib import admin
from django.contrib.auth.models import User

from .models import Doctor
from .forms import DoctorRegistrationForm
from core.models import UserProfile


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):

    list_display = (
        'doctor_id',
        'name',
        'specialty',
        'phone'
    )

    search_fields = ('name', 'specialty')

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs['form'] = DoctorRegistrationForm

        return super().get_form(request, obj, **kwargs)

    def save_model(self, request, obj, form, change):

        super().save_model(request, obj, form, change)

        if not change:

            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=obj.name
            )

            profile, created = UserProfile.objects.get_or_create(
                user=user
            )

            profile.role = 'doctor'
            profile.doctor = obj
            profile.save()

    
    def delete_model(self, request, obj):
        profile = getattr(obj, 'user_profile', None)

        if profile:
            profile.user.delete()

        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        for doctor in queryset:
            profile = getattr(doctor, 'user_profile', None)

            if profile:
                profile.user.delete()

        super().delete_queryset(request, queryset)

