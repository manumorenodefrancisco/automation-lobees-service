import os
import time

import requests, json
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from Forms.models import AutomationTask
from Forms.serializers import AutomationTaskSerializer
from django.db import transaction
from django.views.decorators.csrf import csrf_exempt, csrf_protect, ensure_csrf_cookie
from django.utils.decorators import method_decorator

#N8N_WEBHOOK_NOTIFY = os.getenv('N8N_WEBHOOK_NOTIFY')


@csrf_exempt #-> permite que las peticiones POST externas accedan al endpoint sin necesitar el token CSRF.
@transaction.atomic #-> para que no de error "database is locked" en n8n.
def save_task(request):
    time.sleep(0.25)
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Hazlo por POST'}, status=405)
    data = json.loads(request.body)
    n8n_url = data.get('n8n_url', '').replace('p://localhost:5678', 'ps://n8n.mpforall.com')
    parent_id = data.get('previoustaskid')

    try:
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
                'parenttaskid': data.get('previoustaskid'),
                'n8n_url': n8n_url,
                'created_at': data.get('createdAt')
            }
        )
        # métricas dashboard
        query = AutomationTask.objects.filter(parenttaskid=parent_id)
        metrics = {
            'processed_leads': query.count(),
            'form1_completed': query.filter(response_content__contains='"form_step": 1').count(),
            'form2_completed': query.filter(response_content__contains='"form_step": 2').count(),
            'form3_completed': query.filter(response_content__contains='"form_step": 3').count(),
        }
        
        return JsonResponse({
            'status': 'ok', 
            'taskid': data['taskid'],
            'previoustaskid': data.get('previoustaskid'),
            'current_metrics': metrics
        })
    except Exception as e:
        # Si falla el sqlite reintentar 3 veces con time.sleep
        if "database is locked" in str(e).lower() or "locked" in str(e).lower():
            for i in [0.3, 0.5, 1]:
                time.sleep(i)
                try:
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
                            'parenttaskid': data.get('previoustaskid'),
                            'n8n_url': n8n_url,
                            'created_at': data.get('createdAt')
                        }
                    )
                    query = AutomationTask.objects.filter(parenttaskid=parent_id)
                    metrics = {
                        'processed_leads': query.count(),
                        'form1_completed': query.filter(response_content__contains='"form_step": 1').count(),
                        'form2_completed': query.filter(response_content__contains='"form_step": 2').count(),
                        'form3_completed': query.filter(response_content__contains='"form_step": 3').count(),
                    }
                    return JsonResponse({
                        'status': 'ok', 
                        'taskid': data['taskid'],
                        'previoustaskid': data.get('previoustaskid'),
                        'current_metrics': metrics
                    })
                except:
                    continue
        print(f"error con esa tarea: {e}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
"""
    startdate
    starttime 
    status #status 1 = pending, 3= completed, 2= in progress. 
    submitstatus (3= submited)
    created_at = models.DateTimeField(null=True)
"""

@ensure_csrf_cookie
@csrf_protect
def form_step1(request, task_id):
    try:
        task = AutomationTask.objects.get(task_id=task_id)
    except AutomationTask.DoesNotExist:
        return HttpResponse("Tarea no encontrada", status=404)

    if request.method == 'POST':
        response_data = {
            'form_step': 1,
            'lead_id': task.leadid,
            'response': {
                'interested': request.POST.get('interested') == 'true',
                'reschedule': request.POST.get('reschedule') == 'true',
                'preferred_date': request.POST.get('preferred_date')
            }
        }
        task.response_content = json.dumps(response_data)
        task.save()
        
        # Calcular métricas actualizadas
        all_subtasks = AutomationTask.objects.filter(parenttaskid=task.parenttaskid)
        metrics = {
            'processed_leads': all_subtasks.count(),
            'form1_completed': all_subtasks.filter(response_content__contains='"form_step": 1').count(),
            'form2_completed': all_subtasks.filter(response_content__contains='"form_step": 2').count(),
            'form3_completed': all_subtasks.filter(response_content__contains='"form_step": 3').count(),
        }
        
        if task.n8n_url:
            print(f"DEBUG: Enviando Step 1 a n8n_url: {task.n8n_url}")
            try:
                response = requests.post(task.n8n_url, json={
                    'success': True,
                    'form_step': 1,
                    'taskid': task_id,
                    'response': response_data,
                    'current_metrics': metrics
                }, timeout=5)
                print(f"DEBUG: Respuesta de n8n: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"DEBUG: ERROR al llamar a n8n: {e}")
        
        return HttpResponse("<h1>¡Gracias!</h1><p>Form 1 enviado correctamente.</p>")

    # Si es GET
    return render(request, 'form_step1.html', {'task': task})


@ensure_csrf_cookie
@csrf_protect
def form_step2(request, task_id):
    try:
        task = AutomationTask.objects.get(task_id=task_id)
    except AutomationTask.DoesNotExist:
        return HttpResponse("Tarea no encontrada", status=404)

    if request.method == 'POST':
        response_data = {
            'form_step': 2,
            'lead_id': task.leadid,
            'response': {
                'proposed_time_works': request.POST.get('proposed_time_works') == 'true',
                'preferred_time': request.POST.get('preferred_time'),
                'comments': request.POST.get('comments')
            }
        }
        task.response_content = json.dumps(response_data)
        task.save()
        
        # Calcular métricas actualizadas
        all_subtasks = AutomationTask.objects.filter(parenttaskid=task.parenttaskid)
        metrics = {
            'processed_leads': all_subtasks.count(),
            'form1_completed': all_subtasks.filter(response_content__contains='"form_step": 1').count(),
            'form2_completed': all_subtasks.filter(response_content__contains='"form_step": 2').count(),
            'form3_completed': all_subtasks.filter(response_content__contains='"form_step": 3').count(),
        }
        
        if task.n8n_url:
            print(f"DEBUG: Enviando Step 2 a n8n_url: {task.n8n_url}")
            try:
                response = requests.post(task.n8n_url, json={
                    'success': True,
                    'form_step': 2,
                    'taskid': task_id,
                    'response': response_data,
                    'current_metrics': metrics
                }, timeout=5)
                print(f"DEBUG: Respuesta de n8n: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"DEBUG: ERROR al llamar a n8n: {e}")
        
        return HttpResponse("<h1>¡Gracias!</h1><p>Form 2 enviado correctamente.</p>")

    # Si es GET
    return render(request, 'form_step2.html', {'task': task})


@ensure_csrf_cookie
@csrf_protect
def form_step3(request, task_id):
    try:
        task = AutomationTask.objects.get(task_id=task_id)
    except AutomationTask.DoesNotExist:
        return HttpResponse("Tarea no encontrada", status=404)

    if request.method == 'POST':
        response_data = {
            'form_step': 3,
            'lead_id': task.leadid,
            'response': {
                'final_confirmation': request.POST.get('final_confirmation'),
                'preferred_channel': request.POST.get('preferred_channel'),
                'additional_notes': request.POST.get('additional_notes')
            }
        }
        task.response_content = json.dumps(response_data)
        task.save()
        
        # Calcular métricas actualizadas
        all_subtasks = AutomationTask.objects.filter(parenttaskid=task.parenttaskid)
        metrics = {
            'processed_leads': all_subtasks.count(),
            'form1_completed': all_subtasks.filter(response_content__contains='"form_step": 1').count(),
            'form2_completed': all_subtasks.filter(response_content__contains='"form_step": 2').count(),
            'form3_completed': all_subtasks.filter(response_content__contains='"form_step": 3').count(),
        }
        
        if task.n8n_url:
            print(f"DEBUG: Enviando Step 3 a n8n_url: {task.n8n_url}")
            try:
                response = requests.post(task.n8n_url, json={
                    'success': True,
                    'form_step': 3,
                    'taskid': task_id,
                    'response': response_data,
                    'current_metrics': metrics,
                    'automation_finished': True
                }, timeout=5)
                print(f"DEBUG: Respuesta de n8n: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"DEBUG: ERROR al llamar a n8n: {e}")
        
        return HttpResponse("<h1>¡Gracias!</h1><p>Form 3 enviado. Automatización completada.</p>")

    # Si es GET
    return render(request, 'form_step3.html', {'task': task})