
from django import forms
from .models import MedicalRecord


class MedicalRecordForm(forms.ModelForm):

    class Meta:
        model = MedicalRecord

        fields = [
            'patient',
            'observations',
            'treatment'
        ]

        widgets = {
            'patient': forms.Select(attrs={
                'class': 'form-control'
            }),

            'observations': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter medical observations'
            }),

            'treatment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter prescribed treatment'
            }),
        }
