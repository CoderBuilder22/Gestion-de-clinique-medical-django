
from django import forms
from .models import MedicalRecord, Prescription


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


class PrescriptionForm(forms.ModelForm):

    class Meta:
        model = Prescription

        fields = [
            'medication_name',
            'dosage',
            'duration',
            'instructions',
            'prescribed_at'
        ]

        widgets = {
            'medication_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter medication name'
            }),

            'dosage': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: 500 mg'
            }),

            'duration': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: 7 days'
            }),

            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter instructions'
            }),

            'prescribed_at': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }
