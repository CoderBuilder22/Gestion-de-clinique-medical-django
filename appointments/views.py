
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q

from .models import Appointment
from .forms import AppointmentForm
from notifications.utils import create_notification


def get_doctor(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'doctor' or not profile.doctor:
        return None

    return profile.doctor


def notify_patient(patient, title, message):
    patient_profile = getattr(patient, 'user_profile', None)

    if patient_profile:
        create_notification(
            recipient=patient_profile.user,
            title=title,
            message=message,
            notification_type='appointment',
            target_url='/'
        )


@login_required
def appointment_list(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'appointments/access_denied.html')

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related(
        'patient'
    ).order_by('-date', '-time')

    status_counts = appointments.aggregate(
        pending=Count('appointment_id', filter=Q(status='Pending')),
        confirmed=Count('appointment_id', filter=Q(status='Confirmed')),
        cancelled=Count('appointment_id', filter=Q(status='Cancelled')),
        completed=Count('appointment_id', filter=Q(status='Completed')),
    )

    return render(request, 'appointments/list.html', {
        'appointments': appointments,
        'status_counts': status_counts,
    })


@login_required
def add_appointment(request):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'appointments/access_denied.html')

    form = AppointmentForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        appointment = form.save(commit=False)
        appointment.doctor = doctor
        appointment.save()

        notify_patient(
            patient=appointment.patient,
            title='New Appointment',
            message=(
                f'Dr. {doctor.name} created an appointment '
                f'for you on {appointment.date}.'
            )
        )

        return redirect('appointment_list')

    return render(request, 'appointments/form.html', {
        'form': form,
        'title': 'Add Appointment'
    })


@login_required
def edit_appointment(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'appointments/access_denied.html')

    appointment = get_object_or_404(
        Appointment,
        appointment_id=id,
        doctor=doctor
    )

    old_status = appointment.status

    form = AppointmentForm(
        request.POST or None,
        instance=appointment
    )

    if request.method == 'POST' and form.is_valid():

        updated_appointment = form.save()

        if old_status != updated_appointment.status:

            notify_patient(
                patient=updated_appointment.patient,
                title=f'Appointment {updated_appointment.status}',
                message=(
                    f'Your appointment with Dr. {doctor.name} '
                    f'is now {updated_appointment.status.lower()}.'
                )
            )

        return redirect('appointment_list')

    return render(request, 'appointments/form.html', {
        'form': form,
        'title': 'Edit Appointment'
    })


@login_required
def delete_appointment(request, id):

    doctor = get_doctor(request)

    if doctor is None:
        return render(request, 'appointments/access_denied.html')

    appointment = get_object_or_404(
        Appointment,
        appointment_id=id,
        doctor=doctor
    )

    if request.method == 'POST':

        appointment.delete()
        return redirect('appointment_list')

    return render(request, 'appointments/confirm_delete.html', {
        'appointment': appointment
    })
