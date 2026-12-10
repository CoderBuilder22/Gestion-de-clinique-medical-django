
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction

from .models import Patient
from .forms import PatientForm, PatientRegistrationForm


def patient_list(request):

    patients = Patient.objects.all()

    return render(request, 'patients/list.html', {
        'patients': patients
    })


@transaction.atomic
def add_patient(request):

    form = PatientRegistrationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        patient = form.save()

        user = User.objects.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password'],
            first_name=patient.first_name,
            last_name=patient.last_name
        )

        profile = user.profile
        profile.role = 'patient'
        profile.patient = patient
        profile.save()

        return redirect('patient_list')

    return render(request, 'patients/form.html', {
        'form': form,
        'title': 'Register Patient',
        'is_registration': True
    })


def edit_patient(request, id):

    patient = get_object_or_404(Patient, patient_id=id)

    form = PatientForm(request.POST or None, instance=patient)

    if request.method == 'POST' and form.is_valid():

        form.save()

        return redirect('patient_list')

    return render(request, 'patients/form.html', {
        'form': form,
        'title': 'Edit Patient',
        'is_registration': False
    })


def delete_patient(request, id):

    patient = get_object_or_404(Patient, patient_id=id)

    if request.method == 'POST':

        patient.delete()

        return redirect('patient_list')

    return render(request, 'patients/confirm_delete.html', {
        'patient': patient
    })
