import hashlib
import time
from functools import wraps

from django.http import JsonResponse

from apps.data_core.models import SystemConfig


def _get_stored_password():
    try:
        config = SystemConfig.objects.get(config_key='admin_password')
        return config.config_value
    except SystemConfig.DoesNotExist:
        return 'admin123'


def generate_token(password):
    hour_timestamp = str(int(time.time() // 3600))
    raw = password + hour_timestamp + 'crisis_system_salt'
    return hashlib.md5(raw.encode()).hexdigest()


def verify_token(token):
    stored = _get_stored_password()
    current = generate_token(stored)
    return token == current


def admin_required(view_func):
    """管理端 API 鉴权装饰器"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        token = request.headers.get('X-Admin-Token', '')
        if not token:
            token = request.GET.get('token', '')

        if not verify_token(token):
            return JsonResponse({
                'code': 401,
                'msg': '未授权访问，请先登录',
            })

        return view_func(request, *args, **kwargs)

    return wrapper
