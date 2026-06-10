import json
import os
import pickle
import subprocess
import sys
from datetime import date, timedelta

from django.db.models import Count
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from apps.data_core.models import (
    Country, MacroIndicator, MarketData, InterestRate, SystemConfig,
)
from apps.knowledge.models import CrisisEvent, KnowledgeArticle
from apps.alert_engine.models import AlertRecord
from apps.simulation.models import SimulationRecord
from .auth import generate_token, verify_token, admin_required

MODEL_META_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'alert_engine', 'ml_model', 'model_meta.pkl',
)


# ============================================================
#  鉴权
# ============================================================

@csrf_exempt
def admin_login(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'msg': '请求方式错误'})

    try:
        data = json.loads(request.body)
        input_password = data.get('password', '')
    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'msg': '参数格式错误'})

    try:
        config = SystemConfig.objects.get(config_key='admin_password')
        stored_password = config.config_value
    except SystemConfig.DoesNotExist:
        stored_password = 'admin123'

    if input_password == stored_password:
        token = generate_token(stored_password)
        return JsonResponse({
            'code': 200,
            'msg': '登录成功',
            'data': {'token': token, 'expire_in': 3600},
        })
    else:
        return JsonResponse({'code': 401, 'msg': '密码错误'})


@csrf_exempt
def admin_verify(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'msg': '请求方式错误'})

    try:
        data = json.loads(request.body)
        token = data.get('token', '')
    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'msg': '参数格式错误'})

    if verify_token(token):
        return JsonResponse({'code': 200, 'msg': 'Token有效'})
    else:
        return JsonResponse({'code': 401, 'msg': 'Token无效或已过期'})


# ============================================================
#  数据源管理
# ============================================================

@admin_required
def data_status(request):
    """GET /api/admin/data/status/"""
    macro_count = MacroIndicator.objects.count()
    market_count = MarketData.objects.count()
    rate_count = InterestRate.objects.count()
    crisis_count = CrisisEvent.objects.count()
    article_count = KnowledgeArticle.objects.count()
    alert_count = AlertRecord.objects.count()
    simulation_count = SimulationRecord.objects.count()

    # 按国家分布
    data_by_country = []
    for c in Country.objects.all():
        cnt = MarketData.objects.filter(country=c).count()
        data_by_country.append({'name': c.name, 'count': cnt})

    # 近12月预警趋势
    today = date.today()
    alert_trend = []
    for m in range(11, -1, -1):
        month_start = date(today.year, today.month, 1)
        for _ in range(m):
            month_start = (month_start - timedelta(days=1))
            month_start = date(month_start.year, month_start.month, 1)
        cnt = AlertRecord.objects.filter(
            create_time__year=month_start.year,
            create_time__month=month_start.month,
        ).count()
        alert_trend.append({
            'month': month_start.strftime('%Y-%m'),
            'count': cnt,
        })

    return JsonResponse({
        'code': 200,
        'data': {
            'macro_data_count': macro_count,
            'market_data_count': market_count,
            'interest_rate_count': rate_count,
            'crisis_event_count': crisis_count,
            'article_count': article_count,
            'alert_count': alert_count,
            'simulation_count': simulation_count,
            'data_by_country': data_by_country,
            'alert_trend': alert_trend[-12:],
        },
    })


@admin_required
@csrf_exempt
def fetch_all(request):
    """POST /api/admin/data/fetch-all/ — 一键拉取所有数据"""
    manage_py = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        'manage.py',
    )
    python = sys.executable
    results = {}

    for cmd in ['fetch_market', 'fetch_vix', 'fetch_rates']:
        try:
            result = subprocess.run(
                [python, manage_py, cmd],
                capture_output=True, text=True, timeout=300,
                cwd=os.path.dirname(manage_py),
            )
            success = result.returncode == 0
            results[cmd] = {
                'status': 'success' if success else 'failure',
                'message': result.stdout[-200:] if result.stdout else result.stderr[-200:],
            }
        except subprocess.TimeoutExpired:
            results[cmd] = {'status': 'failure', 'message': '拉取超时'}
        except Exception as e:
            results[cmd] = {'status': 'failure', 'message': str(e)}

    return JsonResponse({'code': 200, 'msg': '数据拉取完成', 'data': results})


@admin_required
@csrf_exempt
def fetch_source(request, source):
    """POST /api/admin/data/fetch/{source}/"""
    cmd_map = {
        'macro': 'fetch_macro',
        'market': 'fetch_market',
        'rates': 'fetch_rates',
        'vix': 'fetch_vix',
    }
    cmd = cmd_map.get(source, source)

    manage_py = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        'manage.py',
    )
    python = sys.executable

    try:
        result = subprocess.run(
            [python, manage_py, cmd],
            capture_output=True, text=True, timeout=300,
            cwd=os.path.dirname(manage_py),
        )
        success = result.returncode == 0
        return JsonResponse({
            'code': 200 if success else 500,
            'msg': f'{source} 拉取{"成功" if success else "失败"}',
            'data': {
                'stdout': result.stdout[-500:],
                'stderr': result.stderr[-500:] if not success else '',
            },
        })
    except subprocess.TimeoutExpired:
        return JsonResponse({'code': 500, 'msg': f'{source} 拉取超时'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@admin_required
def data_logs(request):
    """GET /api/admin/data/logs/ — 数据拉取日志（简化版，返回最近操作记录）"""
    # 目前没有独立日志表，返回占位数据
    logs = [
        {
            'source': 'market',
            'status': 'success',
            'message': f'MarketData 共计 {MarketData.objects.count()} 条记录',
            'created_at': date.today().isoformat(),
        },
        {
            'source': 'rates',
            'status': 'success',
            'message': f'InterestRate 共计 {InterestRate.objects.count()} 条记录',
            'created_at': date.today().isoformat(),
        },
    ]
    return JsonResponse({'code': 200, 'data': logs})


# ============================================================
#  模型管理
# ============================================================

@admin_required
def model_info(request):
    """GET /api/admin/model/info/"""
    if os.path.exists(MODEL_META_PATH):
        with open(MODEL_META_PATH, 'rb') as f:
            meta = pickle.load(f)
        data = {
            'model_version': meta.get('model_version', 'v1.0'),
            'sample_count': meta.get('n_samples', 0),
            'feature_count': meta.get('n_features', 10),
            'auc': meta.get('auc', None),
            'f1': meta.get('f1', None),
            'feature_importance': meta.get('feature_importance', {}),
        }
    else:
        data = {
            'model_version': 'rule_based',
            'sample_count': 0,
            'feature_count': 10,
            'auc': None,
            'f1': None,
            'feature_importance': {
                'GDP_growth': 0.28,
                'VIX_level': 0.22,
                'unemployment': 0.18,
                'CPI': 0.15,
                'term_spread': 0.12,
                'TED_spread': 0.10,
                'stock_return_1y': 0.08,
                'VIX_change_3m': 0.03,
            },
        }

    return JsonResponse({'code': 200, 'data': data})


@admin_required
@csrf_exempt
def model_retrain(request):
    """POST /api/admin/model/retrain/ — 触发模型训练"""
    manage_py = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        'manage.py',
    )
    python = sys.executable

    try:
        result = subprocess.run(
            [python, manage_py, 'train_model'],
            capture_output=True, text=True, timeout=600,
            cwd=os.path.dirname(manage_py),
        )
        if result.returncode == 0:
            return JsonResponse({
                'code': 200,
                'msg': '模型训练完成',
                'data': {'log': result.stdout[-1000:]},
            })
        else:
            return JsonResponse({
                'code': 500,
                'msg': '模型训练失败',
                'data': {'log': result.stderr[-1000:]},
            })
    except subprocess.TimeoutExpired:
        return JsonResponse({'code': 500, 'msg': '模型训练超时'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


# ============================================================
#  系统配置管理
# ============================================================

@admin_required
def system_config_list(request):
    """GET /api/admin/system/config/"""
    configs = SystemConfig.objects.all().order_by('id')
    data = [
        {
            'id': c.id,
            'config_key': c.config_key,
            'config_value': c.config_value,
            'description': c.description,
        }
        for c in configs
    ]
    return JsonResponse({'code': 200, 'data': data})


@admin_required
@csrf_exempt
def system_config_update(request):
    """PUT /api/admin/system/config/ — 保存单个配置项"""
    if request.method not in ('PUT', 'POST'):
        return JsonResponse({'code': 400, 'msg': '请求方式错误'})

    try:
        data = json.loads(request.body)
        key = data.get('key', '')
        value = data.get('value', '')
    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'msg': '参数格式错误'})

    if not key:
        return JsonResponse({'code': 400, 'msg': '缺少配置键名'})

    try:
        config = SystemConfig.objects.get(config_key=key)
        config.config_value = value
        config.save(update_fields=['config_value'])
        return JsonResponse({'code': 200, 'msg': '配置更新成功'})
    except SystemConfig.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '配置项不存在'})
