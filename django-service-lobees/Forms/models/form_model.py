from django.db import models
from django.utils import timezone
from django.db.models import JSONField

class AutomationTask(models.Model):
    task_id = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    startdate = models.DateField(null=True)
    starttime = models.TimeField(null=True)
    status = models.CharField(max_length=50, null=True)
    executionstatus = models.CharField(max_length=50, null=True)
    lead_email = models.EmailField(null=True)
    lead_name = models.CharField(max_length=200, null=True)
    lead_phone = models.CharField(max_length=20, null=True)
    lead_company = models.CharField(max_length=200, null=True)
    payload = JSONField(null=True)
    created_at = models.DateTimeField(null=True)
    # Campos antiguos que mantenemos por compatibilidad
    lead_id = models.CharField(max_length=100, null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    response_content = models.TextField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    n8n_url = models.URLField(max_length=500, blank=True, null=True)

    def __str__(self):
        return f"{self.title} - {self.task_id}"
