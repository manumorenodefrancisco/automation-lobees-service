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
    submitstatus = models.CharField(max_length=50, null=True)
    leadtitle = models.CharField(max_length=200, null=True)
    leademail = models.EmailField(null=True)
    leadphone = models.CharField(max_length=20, null=True)
    leadid = models.CharField(max_length=100, null=True)
    parenttaskid = models.CharField(max_length=100, null=True)
    n8n_url = models.URLField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(null=True)
    response_content = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} - {self.task_id}"
