from django.urls import path
from . import views

urlpatterns = [
    # 用户端
    path('articles/', views.article_list, name='article_list'),
    path('articles/<int:pk>/', views.article_detail, name='article_detail'),
    # 危机事件
    path('crisis-events/', views.crisis_event_list, name='crisis_event_list'),
]
