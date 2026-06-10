import json
from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.knowledge.models import CrisisEvent
from apps.data_core.models import MarketData, MacroIndicator, InterestRate

KEY_EVENTS = {
    1: [
        {'date': '1997-07-02', 'label': '泰国宣布放弃固定汇率制，泰铢暴跌'},
        {'date': '1997-07-11', 'label': '菲律宾比索被迫贬值'},
        {'date': '1997-08-14', 'label': '印尼盾大幅贬值，印尼求助IMF'},
        {'date': '1997-10-23', 'label': '香港恒生指数暴跌10.4%'},
        {'date': '1997-11-17', 'label': '韩国韩元暴跌，韩国求助IMF'},
        {'date': '1997-12-23', 'label': '韩国获IMF 580亿美元救助'},
    ],
    2: [
        {'date': '2000-03-10', 'label': '纳斯达克指数达到5048点峰值'},
        {'date': '2000-04-03', 'label': '微软反垄断案裁决，科技股恐慌'},
        {'date': '2001-01-03', 'label': '美联储突然降息50个基点'},
        {'date': '2001-09-17', 'label': '911事件后股市暴跌，停市四天'},
        {'date': '2002-07-22', 'label': 'WorldCom申请破产，历史最大破产案'},
        {'date': '2002-10-09', 'label': '纳斯达克跌至1114点，泡沫底部'},
    ],
    3: [
        {'date': '2007-08-09', 'label': '法国巴黎银行冻结三只基金'},
        {'date': '2008-03-16', 'label': '贝尔斯登被摩根大通收购'},
        {'date': '2008-07-11', 'label': 'IndyMac银行倒闭'},
        {'date': '2008-09-07', 'label': '美国政府接管房利美和房地美'},
        {'date': '2008-09-15', 'label': '雷曼兄弟申请破产'},
        {'date': '2008-09-16', 'label': 'AIG被美国政府接管'},
        {'date': '2008-10-03', 'label': '美国国会通过7000亿美元TARP救助法案'},
        {'date': '2009-03-09', 'label': '道琼斯指数触底6440点，市场开始反弹'},
    ],
    4: [
        {'date': '2010-04-23', 'label': '希腊正式请求欧盟和IMF救助'},
        {'date': '2010-05-10', 'label': '欧盟批准7500亿欧元救助计划'},
        {'date': '2010-11-21', 'label': '爱尔兰成为第二个请求救助的欧元区国家'},
        {'date': '2011-04-07', 'label': '葡萄牙请求救助'},
        {'date': '2011-07-21', 'label': '欧元区峰会同意希腊债务减记50%'},
        {'date': '2012-07-26', 'label': '欧洲央行行长称"不惜一切代价"保卫欧元'},
    ],
    5: [
        {'date': '2020-02-19', 'label': '标普500指数达到历史新高3386点'},
        {'date': '2020-02-24', 'label': '意大利疫情暴发，全球股市开始下跌'},
        {'date': '2020-03-09', 'label': '美股触发一级熔断，原油暴跌24%'},
        {'date': '2020-03-12', 'label': '美股触发二级熔断，全球股市黑色星期四'},
        {'date': '2020-03-16', 'label': '美股再次熔断，VIX飙升至82.69历史新高'},
        {'date': '2020-03-23', 'label': '美联储宣布无限量QE，市场开始企稳'},
    ],
}

def _get_key_events(crisis_id):
    events = KEY_EVENTS.get(crisis_id)
    if events:
        return events
    try:
        crisis = CrisisEvent.objects.get(id=crisis_id)
        if crisis.trigger_event:
            return [{
                'date': crisis.start_date.isoformat(),
                'label': crisis.trigger_event,
                'vix': None,
                'sp500': None,
            }]
    except CrisisEvent.DoesNotExist:
        pass
    return []


@api_view(['GET'])
def crisis_events(request):
    """可回放的危机事件列表"""
    events = CrisisEvent.objects.all().order_by('start_date')
    data = []
    for e in events:
        data.append({
            'id': e.id,
            'name': e.name,
            'short_name': e.short_name,
            'start_date': e.start_date.isoformat(),
            'end_date': e.end_date.isoformat(),
            'peak_date': e.peak_date.isoformat() if e.peak_date else None,
            'severity_level': e.severity_level,
            'color_code': e.color_code,
            'countries_involved': json.loads(e.countries_involved) if isinstance(e.countries_involved, str) else e.countries_involved,
            'trigger_event': e.trigger_event,
        })
    return Response({'code': 200, 'data': data})


@api_view(['GET'])
def crisis_detail(request, crisis_id):
    """获取回放时间轴数据"""
    try:
        crisis = CrisisEvent.objects.get(id=crisis_id)
    except CrisisEvent.DoesNotExist:
        return Response({'code': 404, 'msg': '危机事件不存在'})

    start = crisis.start_date.isoformat()
    end = crisis.end_date.isoformat()

    # VIX 数据（美国）
    vix_data = list(MarketData.objects.filter(
        data_type='VIX', record_date__gte=start, record_date__lte=end
    ).order_by('record_date'))

    # 标普500
    sp500_data = list(MarketData.objects.filter(
        data_type='stock_index', country__code='US',
        record_date__gte=start, record_date__lte=end
    ).order_by('record_date'))

    # 利率数据
    rates_data = list(InterestRate.objects.filter(
        rate_type='term_spread', record_date__gte=start, record_date__lte=end
    ).order_by('record_date'))

    # 涉及国家的GDP数据
    involved_ids = json.loads(crisis.countries_involved) if isinstance(crisis.countries_involved, str) else (crisis.countries_involved or [])
    countries_data = {}
    for cid in (involved_ids or []):
        gdp_qs = MacroIndicator.objects.filter(
            country_id=cid, indicator_name='GDP_growth',
            record_year__gte=crisis.start_date.year,
            record_year__lte=crisis.end_date.year,
        ).order_by('record_year')
        countries_data[str(cid)] = {
            'gdp': [{'year': m.record_year, 'value': float(m.value) if m.value else None} for m in gdp_qs]
        }

    key_events = _get_key_events(crisis.id)

    return Response({
        'code': 200,
        'data': {
            'crisis': {
                'id': crisis.id,
                'name': crisis.name,
                'start_date': crisis.start_date.isoformat(),
                'end_date': crisis.end_date.isoformat(),
                'peak_date': crisis.peak_date.isoformat() if crisis.peak_date else None,
                'severity_level': crisis.severity_level,
            },
            'key_events': key_events,
            'timeline': {
                'dates': [d.record_date.isoformat() for d in vix_data],
                'series': {
                    'VIX': [float(d.close_price) if d.close_price else None for d in vix_data],
                    'SP500': [float(d.close_price) if d.close_price else None for d in sp500_data],
                    'term_spread': [float(r.value) if r.value else None for r in rates_data],
                }
            },
            'countries_data': countries_data,
        }
    })
