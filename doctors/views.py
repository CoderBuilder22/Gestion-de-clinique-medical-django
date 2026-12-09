
from django.shortcuts import render, redirect, get_object_or_404
from .models import Doctor
from .forms import DoctorForm


def doctor_list(request):
    doctors = Doctor.objects.all()

    return render(request, 'doctors/list.html', {
        'doctors': doctors
    })


def add_doctor(request):
    form = DoctorForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('doctor_list')

    return render(request, 'doctors/form.html', {
        'form': form,
        'title': 'Add Doctor'
    })


def edit_doctor(request, id):
    doctor = get_object_or_404(Doctor, doctor_id=id)

    form = DoctorForm(request.POST or None, instance=doctor)

    if form.is_valid():
        form.save()
        return redirect('doctor_list')

    return render(request, 'doctors/form.html', {
        'form': form,
        'title': 'Edit Doctor'
    })


def delete_doctor(request, id):
    doctor = get_object_or_404(Doctor, doctor_id=id)

    if request.method == 'POST':
        doctor.delete()
        return redirect('doctor_list')

    return render(request, 'doctors/confirm_delete.html', {
        'doctor': doctor
    })
