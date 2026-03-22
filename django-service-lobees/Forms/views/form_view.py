import os
import requests
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from Forms.models import LeadResponse
from Forms.serializers import LeadResponseSerializer
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

N8N_WEBHOOK_NOTIFY = os.getenv('N8N_WEBHOOK_NOTIFY')  # set in .env

# Simple HTML form for testing (GET)
def form_step1_view(request, lead_id):
    # In production use templates; here quick HTML for testing
    html = f"""
    <html><body>
      <h1>Form 1 for lead {lead_id}</h1>
      <form method="post" action="/form/step1/submit">
        <input type="hidden" name="lead_id" value="{lead_id}" />
        <button type="submit">Send</button>
      </form>
    </body></html>
    """
    return HttpResponse(html)


class FormStep1Submit(APIView):
    def post(self, request, *args, **kwargs):
        data = request.data if request.data else request.POST.dict()
        lead_id = data.get('lead_id') or data.get('leadId')
        if not lead_id:
            return Response({'error': 'lead_id required'}, status=status.HTTP_400_BAD_REQUEST)

        payload = {
            "lead_id": lead_id,
            "form_step": 1,
            "response": {k:v for k,v in data.items() if k != 'lead_id'}
        }

        lr = LeadResponse.objects.create(lead_id=lead_id, form_step=1, response=payload['response'])
        serializer = LeadResponseSerializer(lr)

        # Notify n8n
        if N8N_WEBHOOK_NOTIFY:
            try:
                # backend notifica n8n con JSON
                requests.post(N8N_WEBHOOK_NOTIFY, json=serializer.data, timeout=5)
            except Exception as e:
                # Log/handle
                print("Error notifying n8n:", e)

        return Response(serializer.data, status=status.HTTP_201_CREATED)