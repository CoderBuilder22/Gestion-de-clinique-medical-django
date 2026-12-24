
from django.db import models
from django.utils import timezone
from doctors.models import Doctor
from patients.models import Patient


class MedicalRecord(models.Model):

    record_id = models.AutoField(primary_key=True)

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='medical_records'
    )

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='medical_records'
    )

    observations = models.TextField()
    treatment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Record {self.record_id} - {self.patient}"


class Prescription(models.Model):

    prescription_id = models.AutoField(primary_key=True)

    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='prescriptions'
    )

    medication_name = models.CharField(max_length=200)

    dosage = models.CharField(max_length=100)

    duration = models.CharField(max_length=100)

    instructions = models.TextField(blank=True)

    prescribed_at = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f"Prescription {self.prescription_id} - {self.medication_name}"


    
class MedicalAnalysis(models.Model):

    analysis_id = models.AutoField(primary_key=True)

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='medical_analyses'
    )

    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.CASCADE,
        related_name='analyses'
    )

    analysis_type = models.CharField(max_length=200)

    result = models.TextField()

    analysis_date = models.DateField()

    def __str__(self):
        return f"Analysis {self.analysis_id} - {self.analysis_type}"
