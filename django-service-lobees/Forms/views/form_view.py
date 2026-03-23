import os
import requests, json
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from Forms.models import AutomationTask
from Forms.serializers import AutomationTaskSerializer
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

N8N_WEBHOOK_NOTIFY = os.getenv('N8N_WEBHOOK_NOTIFY')  # set in .env


@csrf_exempt #-> permite que las peticiones POST externas accedan al endpoint sin necesitar el token CSRF.
def save_task(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Hazlo por POST'}, status=405)
    data = json.loads(request.body)

    lead = data.get('lead', {})

    AutomationTask.objects.update_or_create(
        task_id=data['taskid'],
        defaults={
            'title': data['title'],
            'description': data['description'],
            'startdate': data.get('startdate'),
            'starttime': data.get('starttime'),
            'status': data.get('status'),
            'executionstatus': data.get('executionstatus'),
            'lead_email': lead.get('email'),
            'lead_name': lead.get('name'),
            'lead_phone': lead.get('phone'),
            'lead_company': lead.get('company'),
            'payload': data.get('payload'),
            'created_at': data.get('createdAt')
        }
    )
    return JsonResponse({'status': 'ok', 'taskid': data['taskid']})


def form(request, task_id):
    html = f"""
    <html><body>
      <h1>Form</h1>
      <form method="post" action="/api/form">
        <!--<label>{{ request.GET.title }}</label>
        <input type="hidden" name="taskid" value="{{ request.GET.taskid }}">-->
        <input type="text" name="respuesta_usuario" placeholder="Escribe aquí...">
        <button type="submit">Enviar Formulario</button>
      </form>
    </body></html>
    """
    task = AutomationTask.objects.get(task_id=task_id)

    if request.method == 'POST':
        # 1. Guardamos la respuesta en SQLite
        task.response_content = request.POST.get('respuesta')
        task.is_completed = True
        task.save()

        # 2. AVISAMOS A n8n para que siga con la siguiente tarea
        if task.n8n_url:
            requests.post(task.n8n_url, json={'status': 'completed'})

        return HttpResponse("¡Gracias! Formulario enviado.")

    # Si es GET, pintamos el formulario
    return HttpResponse(html)
