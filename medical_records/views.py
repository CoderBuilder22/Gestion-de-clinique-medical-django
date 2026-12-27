
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from .models import MedicalRecord, Prescription, MedicalAnalysis
from .forms import MedicalRecordForm, PrescriptionForm, MedicalAnalysisForm

from notifications.utils import create_notification

# PDF libraries
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def get_doctor(request):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'doctor' or not profile.doctor:
        return None

    return profile.doctor


def notify_patient(patient, title, message, notification_type):

    patient_profile = getattr(
        patient,
        'user_profile',
        None
    )

    if patient_profile:

        create_notification(
            recipient=patient_profile.user,
            title=title,
            message=message,
            notification_type=notification_type,
            target_url='/'
        )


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

        notify_patient(
            patient=record.patient,
            title='New Medical Record',
            message=f'Dr. {doctor.name} added a new medical record.',
            notification_type='medical_record'
        )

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
def all_prescriptions(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    prescriptions = Prescription.objects.filter(
        medical_record__doctor=doctor
    ).select_related(
        'medical_record',
        'medical_record__patient'
    ).order_by('-prescribed_at')

    return render(request, 'medical_records/all_prescriptions.html', {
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

        notify_patient(
            patient=record.patient,
            title='New Prescription',
            message=(
                f'Dr. {doctor.name} prescribed '
                f'{prescription.medication_name}.'
            ),
            notification_type='prescription'
        )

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

        notify_patient(
            patient=analysis.patient,
            title='New Medical Analysis',
            message=(
                f'Dr. {doctor.name} added a new medical analysis: '
                f'{analysis.analysis_type}.'
            ),
            notification_type='analysis'
        )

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


@login_required
def export_medical_analysis_pdf(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'medical_records/access_denied.html')

    analysis = get_object_or_404(
        MedicalAnalysis.objects.select_related(
            'patient',
            'medical_record',
            'medical_record__patient',
            'medical_record__doctor'
        ),
        analysis_id=id,
        medical_record__doctor=doctor
    )

    patient = analysis.patient
    record = analysis.medical_record

    if patient.patient_id != record.patient_id:
        return HttpResponse(
            "Invalid patient and medical record association.",
            status=400
        )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Title'],
        alignment=TA_CENTER,
        textColor=colors.HexColor('#172b4d'),
        fontSize=20,
        spaceAfter=20
    )

    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        textColor=colors.HexColor('#172b4d'),
        fontSize=13,
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles['BodyText']

    elements = []

    def safe_text(value):
        return escape(
            str(value if value not in (None, '') else 'N/A')
        ).replace('\n', '<br/>')

    def create_section(title, data):

        elements.append(
            Paragraph(title, section_style)
        )

        table_data = []

        for label, value in data:

            table_data.append([
                Paragraph(f"<b>{label}</b>", normal_style),
                Paragraph(safe_text(value), normal_style)
            ])

        table = Table(
            table_data,
            colWidths=[5 * cm, 11 * cm]
        )

        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1),
             colors.HexColor('#f0f3f7')),

            ('GRID', (0, 0), (-1, -1),
             0.5, colors.HexColor('#cccccc')),

            ('VALIGN', (0, 0), (-1, -1), 'TOP'),

            ('PADDING', (0, 0), (-1, -1), 8),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 12))

    elements.append(
        Paragraph("MEDICAL ANALYSIS REPORT", title_style)
    )

    elements.append(
        Paragraph(
            f"Analysis ID: {analysis.analysis_id}",
            normal_style
        )
    )

    elements.append(Spacer(1, 15))

    create_section("1. Patient Information", [
        ("Patient ID", patient.patient_id),
        ("Patient Name",
         f"{patient.first_name} {patient.last_name}"),
        ("Age", patient.age),
        ("Address", patient.address),
        ("Phone Number", patient.phone),
    ])

    create_section("2. Medical Record Information", [
        ("Record ID", record.record_id),
        ("Doctor Name", record.doctor.name),
        ("Observations", record.observations),
        ("Treatment", record.treatment),
        ("Creation Date",
         record.created_at.strftime("%d/%m/%Y %H:%M")),
    ])

    create_section("3. Medical Analysis", [
        ("Analysis ID", analysis.analysis_id),
        ("Analysis Type", analysis.analysis_type),
        ("Result", analysis.result),
        ("Analysis Date",
         analysis.analysis_date.strftime("%d/%m/%Y")),
    ])

    document.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="medical_analysis_'
        f'{analysis.analysis_id}.pdf"'
    )

    return response
