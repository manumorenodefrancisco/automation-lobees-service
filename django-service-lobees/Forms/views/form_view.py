import os
import requests, json
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from Forms.models import AutomationTask
from Forms.serializers import AutomationTaskSerializer
from django.views.decorators.csrf import csrf_exempt, csrf_protect, ensure_csrf_cookie
from django.utils.decorators import method_decorator

#N8N_WEBHOOK_NOTIFY = os.getenv('N8N_WEBHOOK_NOTIFY')


@csrf_exempt #-> permite que las peticiones POST externas accedan al endpoint sin necesitar el token CSRF.
def save_task(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Hazlo por POST'}, status=405)
    data = json.loads(request.body)

    n8n_url = data.get('n8n_url', '').replace('localhost:5678', 'n8n.mpforall.com')

    AutomationTask.objects.update_or_create(
        task_id=data['taskid'],
        defaults={
            'title': data['title'],
            'description': data['description'],
            'startdate': data.get('startdate'),
            'starttime': data.get('starttime') if data.get('starttime')!='' else None,
            'status': data.get('status'),
            'submitstatus': data.get('submitstatus'),
            'leadtitle': data.get('leadtitle'),
            'leademail': data.get('leademail'),
            'leadphone': data.get('leadphone'),
            'leadid': data.get('leadid'),
            'n8n_url': n8n_url,
            'created_at': data.get('createdAt')
        }
    )
    return JsonResponse({'status': 'ok', 'taskid': data['taskid']})

"""
    startdate
    starttime 
    status #status 1 = pending, 3= completed, 2= in progress. 
    executionstatus #executionstatus 0=no executed.  submitstatus 3= submited
    payload = JSONField(null=True)
    created_at = models.DateTimeField(null=True)
    response_content = models.TextField(blank=True, null=True)
    #No hacen falta: lead_id, due_date, is_completed, n8n_url 
"""

@ensure_csrf_cookie
@csrf_protect
def form(request, task_id):
    try:
        task = AutomationTask.objects.get(task_id=task_id)
    except AutomationTask.DoesNotExist:
        return HttpResponse("Tarea no encontrada", status=404)

    if request.method == 'POST':
        # Guardar respuesta
        task.response_content = request.POST.get('respuesta_usuario')
        task.save()
        if task.n8n_url:
            try:
                requests.post(task.n8n_url, json={
                    'success': True,
                    'status': 'completed',
                    'submitstatus': '3',
                    'taskid': task_id,
                    'respuesta': task.response_content
                }, timeout=5)
            except Exception as e:
                print(f"DEBUG: ERROR al llamar a n8n: {e}")
        return HttpResponse("<h1>¡Gracias!</h1><p>Tu respuesta ha sido enviada con éxito.</p>")
        #return JsonResponse({'status': 'completed', 'message': '¡Gracias! Formulario enviado.', })

    # Si es GET
    return render(request, 'form.html', {'task': task})