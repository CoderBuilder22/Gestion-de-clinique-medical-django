
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import MedicalRecord
from .forms import MedicalRecordForm


def get_doctor(request):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'doctor' or not profile.doctor:
        return None

    return profile.doctor


@login_required
def medical_record_list(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    records = MedicalRecord.objects.filter(
        doctor=doctor
    ).select_related('patient', 'doctor')

    return render(request, 'medical_records/list.html', {
        'records': records
    })


@login_required
def add_medical_record(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    form = MedicalRecordForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        record = form.save(commit=False)
        record.doctor = doctor
        record.save()

        return redirect('medical_record_list')

    return render(request, 'medical_records/form.html', {
        'form': form,
        'title': 'Add Medical Record'
    })


@login_required
def edit_medical_record(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=id,
        doctor=doctor
    )

    form = MedicalRecordForm(
        request.POST or None,
        instance=record
    )

    if request.method == 'POST' and form.is_valid():

        form.save()
        return redirect('medical_record_list')

    return render(request, 'medical_records/form.html', {
        'form': form,
        'title': 'Edit Medical Record'
    })


@login_required
def delete_medical_record(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=id,
        doctor=doctor
    )

    if request.method == 'POST':

        record.delete()
        return redirect('medical_record_list')

    return render(request, 'medical_records/confirm_delete.html', {
        'record': record
    })
