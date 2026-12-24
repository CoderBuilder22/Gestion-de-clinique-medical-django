from django.contrib import admin
from .models import MedicalRecord, Prescription , MedicalAnalysis


admin.site.register(MedicalRecord)
admin.site.register(Prescription)
admin.site.register(MedicalAnalysis)