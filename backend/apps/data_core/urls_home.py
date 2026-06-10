from django.urls import path
from . import views_home

urlpatterns = [
    path('risk-overview/', views_home.risk_overview, name='risk_overview'),
    path('notice/', views_home.notice, name='home_notice'),
    path('stats/', views_home.stats, name='home_stats'),
]
