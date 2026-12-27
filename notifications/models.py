from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('appointment', 'Appointment'),
        ('message', 'Message'),
        ('medical_record', 'Medical Record'),
        ('prescription', 'Prescription'),
        ('analysis', 'Medical Analysis'),
    ]

    notification_id = models.AutoField(primary_key=True)

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES
    )

    target_url = models.CharField(
        max_length=500,
        blank=True
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.recipient.username}"
