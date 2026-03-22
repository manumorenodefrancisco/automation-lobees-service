from django.urls import path
from . import views

urlpatterns = [
    path('form/step1/<str:lead_id>/', views.form_step1_view, name='form-step1'),
    path('form/step1/submit', views.FormStep1Submit.as_view(), name='form-step1-submit'),
    # add step2 and step3 similarly
]