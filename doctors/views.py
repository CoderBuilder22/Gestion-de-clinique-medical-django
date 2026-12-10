
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction

from .models import Doctor
from .forms import DoctorForm, DoctorRegistrationForm


def doctor_list(request):

    doctors = Doctor.objects.all()

    return render(request, 'doctors/list.html', {
        'doctors': doctors
    })


@transaction.atomic
def add_doctor(request):

    form = DoctorRegistrationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        doctor = form.save()

        user = User.objects.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password'],
            first_name=doctor.name
        )

        profile = user.profile
        profile.role = 'doctor'
        profile.doctor = doctor
        profile.save()

        return redirect('doctor_list')

    return render(request, 'doctors/form.html', {
        'form': form,
        'title': 'Register Doctor',
        'is_registration': True
    })


def edit_doctor(request, id):

    doctor = get_object_or_404(Doctor, doctor_id=id)

    form = DoctorForm(request.POST or None, instance=doctor)

    if request.method == 'POST' and form.is_valid():

        form.save()

        return redirect('doctor_list')

    return render(request, 'doctors/form.html', {
        'form': form,
        'title': 'Edit Doctor',
        'is_registration': False
    })


def delete_doctor(request, id):

    doctor = get_object_or_404(Doctor, doctor_id=id)

    if request.method == 'POST':

        doctor.delete()

        return redirect('doctor_list')

    return render(request, 'doctors/confirm_delete.html', {
        'doctor': doctor
    })
