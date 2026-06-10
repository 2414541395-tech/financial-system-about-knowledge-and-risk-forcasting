from django.urls import path
from . import views
from apps.knowledge import views as knowledge_views

urlpatterns = [
    # 鉴权
    path('login/', views.admin_login, name='admin_login'),
    path('verify/', views.admin_verify, name='admin_verify'),
    # 数据源管理
    path('data/status/', views.data_status, name='data_status'),
    path('data/fetch-all/', views.fetch_all, name='fetch_all'),
    path('data/fetch/<str:source>/', views.fetch_source, name='fetch_source'),
    path('data/logs/', views.data_logs, name='data_logs'),
    # 知识库管理
    path('knowledge/articles/', knowledge_views.admin_article_list, name='manage_article_list'),
    path('knowledge/articles/<int:pk>/', knowledge_views.admin_article_detail, name='manage_article_detail'),
    # 模型管理
    path('model/info/', views.model_info, name='model_info'),
    path('model/retrain/', views.model_retrain, name='model_retrain'),
    # 系统配置
    path('system/config/', views.system_config_list, name='system_config_list'),
    path('system/config/update/', views.system_config_update, name='system_config_update'),
]
