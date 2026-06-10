from django.urls import path
from . import views

urlpatterns = [
    path('crisis-events/', views.crisis_events, name='crisis_events'),
    path('correlation-matrix/', views.correlation_matrix, name='correlation_matrix'),
    path('run/', views.run_simulation, name='run_simulation'),
    path('save/', views.save_simulation, name='save_simulation'),
    path('history/', views.simulation_history, name='simulation_history'),
]
