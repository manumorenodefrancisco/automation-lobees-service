from rest_framework import serializers
from Forms.models import AutomationTask

class AutomationTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = AutomationTask
        fields = '__all__'
