from django.db import models
from django.utils import timezone
from django.db.models import JSONField

class LeadResponse(models.Model):
    lead_id = models.CharField(max_length=128)
    form_step = models.PositiveSmallIntegerField()
    response = models.JSONField()  # Django 3.1+; if older, use postgres JSONField
    received_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['lead_id']),
            models.Index(fields=['form_step']),
        ]

    def __str__(self):
        return f"Lead {self.lead_id} - step {self.form_step}"