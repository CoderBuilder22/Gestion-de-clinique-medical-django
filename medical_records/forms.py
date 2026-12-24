from django import forms
from .models import MedicalRecord, Prescription , MedicalAnalysis
from patients.models import Patient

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


    
class MedicalAnalysisForm(forms.ModelForm):

    class Meta:
        model = MedicalAnalysis

        fields = [
            'patient',
            'medical_record',
            'analysis_type',
            'result',
            'analysis_date'
        ]

        widgets = {
            'patient': forms.Select(attrs={
                'class': 'form-control'
            }),

            'medical_record': forms.Select(attrs={
                'class': 'form-control'
            }),

            'analysis_type': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Blood Test, X-Ray, MRI'
            }),

            'result': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter analysis results'
            }),

            'analysis_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }

    def __init__(self, *args, doctor=None, **kwargs):

        super().__init__(*args, **kwargs)

        if doctor:
            self.fields['medical_record'].queryset = (
                MedicalRecord.objects.filter(
                    doctor=doctor
                ).select_related('patient')
            )

            self.fields['patient'].queryset = Patient.objects.filter(
                medical_records__doctor=doctor
            ).distinct()

    def clean(self):

        cleaned_data = super().clean()

        patient = cleaned_data.get('patient')
        medical_record = cleaned_data.get('medical_record')

        if patient and medical_record:
            if medical_record.patient_id != patient.pk:
                raise forms.ValidationError(
                    "The selected patient does not belong to this medical record."
                )

        return cleaned_data

    
    
