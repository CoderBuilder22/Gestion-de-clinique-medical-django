from django.db import models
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
