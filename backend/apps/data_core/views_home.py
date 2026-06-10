from django.db.models import Count, Q
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Country, MacroIndicator, MarketData, InterestRate, SystemConfig
from apps.alert_engine.models import AlertRecord
from apps.knowledge.models import CrisisEvent, KnowledgeArticle


@api_view(['GET'])
def risk_overview(request):
    """全球风险概况 — 各国当前风险状态"""
    countries = Country.objects.all()
    # 取每个国家最新的预警记录
    latest_alerts = {}
    for alert in AlertRecord.objects.order_by('country_id', '-alert_date'):
        if alert.country_id not in latest_alerts:
            latest_alerts[alert.country_id] = alert

    data = []
    for c in countries:
        alert = latest_alerts.get(c.id)
        data.append({
            'id': c.id,
            'name': c.name,
            'code': c.code,
            'flag_emoji': c.flag_emoji,
            'region': c.region,
            'risk_level': alert.risk_level if alert else 'low',
            'risk_probability': float(alert.risk_probability) if alert and alert.risk_probability else 0.0,
        })

    # 取最新数据日期
    latest_market = MarketData.objects.order_by('-record_date').first()
    update_time = latest_market.record_date.isoformat() if latest_market else ''

    return Response({
        'code': 200,
        'data': {
            'update_time': update_time,
            'countries': data,
        }
    })


@api_view(['GET'])
def notice(request):
    """获取系统公告"""
    try:
        config = SystemConfig.objects.get(config_key='home_notice')
        value = config.config_value
    except SystemConfig.DoesNotExist:
        value = ''
    return Response({'code': 200, 'data': {'content': value}})


@api_view(['GET'])
def stats(request):
    """首页统计数据"""
    # 获取 market_data 表中最新的 record_date
    latest_market = MarketData.objects.order_by('-record_date').first()
    latest_market_date = latest_market.record_date.isoformat() if latest_market else None

    # 获取系统公告
    try:
        notice_config = SystemConfig.objects.get(config_key='home_notice')
        home_notice = notice_config.config_value
    except SystemConfig.DoesNotExist:
        home_notice = ''

    return Response({
        'code': 200,
        'data': {
            'country_count': Country.objects.count(),
            'macro_data_count': MacroIndicator.objects.count(),
            'market_data_count': MarketData.objects.count(),
            'interest_rate_count': InterestRate.objects.count(),
            'crisis_event_count': CrisisEvent.objects.count(),
            'article_count': KnowledgeArticle.objects.filter(is_published=True).count(),
            'alert_count': AlertRecord.objects.count(),
            'latest_alert_date': AlertRecord.objects.order_by('-alert_date').first().alert_date.isoformat()
            if AlertRecord.objects.exists() else None,
            'latest_market_date': latest_market_date,
            'home_notice': home_notice,
        }
    })
