
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Appointment
from .forms import AppointmentForm

from django.db.models import Count, Q

def get_doctor(request):
    profile = request.user.profile

    if profile.role != 'doctor' or not profile.doctor:
        return None

    return profile.doctor


from django.db.models import Count, Q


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

    if form.is_valid():
        appointment = form.save(commit=False)
        appointment.doctor = doctor
        appointment.save()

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

    form = AppointmentForm(
        request.POST or None,
        instance=appointment
    )

    if form.is_valid():
        form.save()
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
