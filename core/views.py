
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

from .forms import LoginForm


def user_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():

        user = form.get_user()

        login(request, user)

        return redirect('dashboard')

    return render(request, 'registration/login.html', {
        'form': form
    })


@login_required
def dashboard(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    profile = getattr(request.user, 'profile', None)

    if profile is None:
        return render(
            request,
            'registration/access_denied.html'
        )

    if profile.role == 'doctor':
        return redirect('appointment_list')

    elif profile.role == 'patient':
        return render(
            request,
            'registration/patient_dashboard.html'
        )

    return render(
        request,
        'registration/access_denied.html'
    )


@login_required
def user_logout(request):

    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('dashboard')
