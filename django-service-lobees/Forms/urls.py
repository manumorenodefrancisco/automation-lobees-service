from django.urls import path
from . import views

urlpatterns = [
    #path('form/<str:lead_id>', views.form_step1_view),#GET
    #path('form/submit', views.FormStep1Submit.as_view()),#POST
    path('form/step1/<str:task_id>/', views.form_step1),# POST o GET
    path('form/step2/<str:task_id>/', views.form_step2),# POST o GET
    path('form/step3/<str:task_id>/', views.form_step3),# POST o GET
    #path('form/<str:task_id>/', views.form),# POST o GET
    path('save-task/', views.save_task)
]