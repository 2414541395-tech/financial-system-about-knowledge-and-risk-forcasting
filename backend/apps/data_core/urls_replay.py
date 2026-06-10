from django.urls import path
from . import views_replay

urlpatterns = [
    path('crisis-events/', views_replay.crisis_events, name='replay_crisis_events'),
    path('<int:crisis_id>/', views_replay.crisis_detail, name='replay_crisis_detail'),
]
