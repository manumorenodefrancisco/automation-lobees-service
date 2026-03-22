from rest_framework import serializers
from Forms.models import LeadResponse

class LeadResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadResponse
        fields = ['id', 'lead_id', 'form_step', 'response', 'received_at']