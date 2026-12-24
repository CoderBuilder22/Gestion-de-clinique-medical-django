
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import MedicalRecord, Prescription , MedicalAnalysis
from .forms import MedicalRecordForm, PrescriptionForm , MedicalAnalysisForm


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
    ).select_related(
        'patient', 'doctor'
    ).prefetch_related(
        'prescriptions'
    )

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


@login_required
def prescription_list(request, record_id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=record_id,
        doctor=doctor
    )

    prescriptions = record.prescriptions.all()

    return render(request, 'medical_records/prescription_list.html', {
        'record': record,
        'prescriptions': prescriptions
    })


@login_required
def add_prescription(request, record_id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=record_id,
        doctor=doctor
    )

    form = PrescriptionForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        prescription = form.save(commit=False)
        prescription.medical_record = record
        prescription.save()

        return redirect('prescription_list', record_id=record_id)

    return render(request, 'medical_records/prescription_form.html', {
        'form': form,
        'record': record,
        'title': 'Add Prescription'
    })


@login_required
def edit_prescription(request, record_id, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=record_id,
        doctor=doctor
    )

    prescription = get_object_or_404(
        Prescription,
        prescription_id=id,
        medical_record=record
    )

    form = PrescriptionForm(
        request.POST or None,
        instance=prescription
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        return redirect('prescription_list', record_id=record_id)

    return render(request, 'medical_records/prescription_form.html', {
        'form': form,
        'record': record,
        'title': 'Edit Prescription'
    })


@login_required
def delete_prescription(request, record_id, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    record = get_object_or_404(
        MedicalRecord,
        record_id=record_id,
        doctor=doctor
    )

    prescription = get_object_or_404(
        Prescription,
        prescription_id=id,
        medical_record=record
    )

    if request.method == 'POST':

        prescription.delete()

        return redirect('prescription_list', record_id=record_id)

    return render(request, 'medical_records/prescription_confirm_delete.html', {
        'prescription': prescription,
        'record': record
    })


@login_required
def medical_analysis_list(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    analyses = MedicalAnalysis.objects.filter(
        medical_record__doctor=doctor
    ).select_related(
        'patient', 'medical_record'
    )

    return render(request, 'medical_records/analysis_list.html', {
        'analyses': analyses
    })


@login_required
def add_medical_analysis(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    form = MedicalAnalysisForm(
        request.POST or None,
        doctor=doctor
    )

    if request.method == 'POST' and form.is_valid():

        analysis = form.save()
        return redirect('medical_analysis_list')

    return render(request, 'medical_records/analysis_form.html', {
        'form': form,
        'title': 'Add Medical Analysis'
    })


@login_required
def edit_medical_analysis(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    analysis = get_object_or_404(
        MedicalAnalysis,
        analysis_id=id,
        medical_record__doctor=doctor
    )

    form = MedicalAnalysisForm(
        request.POST or None,
        instance=analysis,
        doctor=doctor
    )

    if request.method == 'POST' and form.is_valid():

        form.save()
        return redirect('medical_analysis_list')

    return render(request, 'medical_records/analysis_form.html', {
        'form': form,
        'title': 'Edit Medical Analysis'
    })


@login_required
def delete_medical_analysis(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    analysis = get_object_or_404(
        MedicalAnalysis,
        analysis_id=id,
        medical_record__doctor=doctor
    )

    if request.method == 'POST':

        analysis.delete()
        return redirect('medical_analysis_list')

    return render(request, 'medical_records/analysis_confirm_delete.html', {
        'analysis': analysis
    })

