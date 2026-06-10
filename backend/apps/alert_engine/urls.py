from django.urls import path
from . import views

urlpatterns = [
    path('countries-status/', views.countries_status, name='countries_status'),
    path('predict/', views.predict, name='predict'),
    path('history/', views.alert_history, name='alert_history'),
    path('ai-analysis/', views.ai_analysis, name='ai_analysis'),
]
