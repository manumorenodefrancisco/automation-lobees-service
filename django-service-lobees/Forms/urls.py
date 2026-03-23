from django.urls import path
from . import views

urlpatterns = [
    #path('form/<str:lead_id>', views.form_step1_view),#GET
    #path('form/submit', views.FormStep1Submit.as_view()),#POST
    path('form/<str:task_id>/', views.form),# POST o GET
    path('save-task/', views.save_task)
]

def getform():
    html="<html><body></body></html>"
    return html