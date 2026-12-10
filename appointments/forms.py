
from django import forms
from .models import Appointment


class AppointmentForm(forms.ModelForm):

    class Meta:
        model = Appointment

        fields = [
            'patient',
            'date',
            'time',
            'status',
            'reason'
        ]

        widgets = {
            'patient': forms.Select(attrs={
                'class': 'form-control'
            }),

            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),
        }
