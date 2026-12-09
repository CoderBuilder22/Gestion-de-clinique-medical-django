
from django.shortcuts import render, redirect, get_object_or_404
from .models import Patient
from .forms import PatientForm


def patient_list(request):
    patients = Patient.objects.all()

    return render(request, 'patients/list.html', {
        'patients': patients
    })


def add_patient(request):
    form = PatientForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('patient_list')

    return render(request, 'patients/form.html', {
        'form': form,
        'title': 'Add Patient'
    })


def edit_patient(request, id):
    patient = get_object_or_404(Patient, patient_id=id)

    form = PatientForm(request.POST or None, instance=patient)

    if form.is_valid():
        form.save()
        return redirect('patient_list')

    return render(request, 'patients/form.html', {
        'form': form,
        'title': 'Edit Patient'
    })


def delete_patient(request, id):
    patient = get_object_or_404(Patient, patient_id=id)

    if request.method == 'POST':
        patient.delete()
        return redirect('patient_list')

    return render(request, 'patients/confirm_delete.html', {
        'patient': patient
    })
