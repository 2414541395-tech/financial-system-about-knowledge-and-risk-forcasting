from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # 首页概览 + 历史回放
    path('api/home/', include('apps.data_core.urls_home')),
    # 数据浏览
    path('api/data/', include('apps.data_core.urls')),
    # 历史回放
    path('api/replay/', include('apps.data_core.urls_replay')),
    # 知识库
    path('api/knowledge/', include('apps.knowledge.urls')),
    # 危机预警
    path('api/alert/', include('apps.alert_engine.urls')),
    # 模拟推演
    path('api/simulation/', include('apps.simulation.urls')),
    # 管理端
    path('api/admin/', include('apps.admin_panel.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
