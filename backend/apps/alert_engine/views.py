from datetime import date

from django.conf import settings
from openai import OpenAI
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.data_core.models import Country
from .models import AlertRecord
from .serializers import AlertRecordSerializer
from .ml_model.predict import predict_country


@api_view(['GET'])
def countries_status(request):
    """
    GET /api/alert/countries-status/
    返回各国当前风险状态（基于最新预警记录）
    """
    countries = Country.objects.all()
    today = date.today()

    data = []
    for country in countries:
        latest = (AlertRecord.objects
                  .filter(country=country)
                  .order_by('-alert_date', '-create_time')
                  .first())

        data.append({
            'id': country.id,
            'name': country.name,
            'code': country.code,
            'flag_emoji': country.flag_emoji,
            'risk_level': latest.risk_level if latest else None,
            'risk_probability': float(latest.risk_probability) if latest and latest.risk_probability else None,
            'alert_date': latest.alert_date.isoformat() if latest and latest.alert_date else None,
            'has_alert': latest is not None,
        })

    return Response({'code': 200, 'data': data})


@api_view(['POST'])
def predict(request):
    """
    POST /api/alert/predict/
    Body: { "country_id": 1 }

    执行预警预测，自动保存到 alert_record 表，返回预测结果
    """
    country_id = request.data.get('country_id')
    if not country_id:
        return Response({'code': 400, 'msg': '请指定 country_id'})

    try:
        result = predict_country(int(country_id))
    except Country.DoesNotExist:
        return Response({'code': 404, 'msg': '国家不存在'})
    except Exception as e:
        return Response({'code': 500, 'msg': f'预测失败: {str(e)}'})

    # 保存预警记录
    record = AlertRecord.objects.create(
        country_id=country_id,
        risk_probability=result['probability'],
        risk_level=result['risk_level'],
        indicator_snapshot=result['indicator_snapshot'],
        feature_importance=result['feature_importance'],
        model_version=result['model_version'],
        alert_date=date.today(),
    )

    response_data = {
        **result,
        'record_id': record.id,
    }

    return Response({'code': 200, 'data': response_data})


@api_view(['GET'])
def alert_history(request):
    """
    GET /api/alert/history/?country_id=1&page=1&page_size=10
    """
    qs = AlertRecord.objects.select_related('country').order_by('-create_time')

    country_id = request.GET.get('country_id', '')
    if country_id and country_id.isdigit():
        qs = qs.filter(country_id=int(country_id))

    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
    except ValueError:
        page, page_size = 1, 10

    total = qs.count()
    start = (page - 1) * page_size
    records = qs[start:start + page_size]

    return Response({
        'code': 200,
        'data': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'records': AlertRecordSerializer(records, many=True).data,
        },
    })


@api_view(['POST'])
def ai_analysis(request):
    """
    POST /api/alert/ai-analysis/
    Body: { "country_id": 1, "indicator_snapshot": {...} }

    调用 DeepSeek API，根据指标数据分析该国的金融危机风险
    """
    country_id = request.data.get('country_id')
    indicator_snapshot = request.data.get('indicator_snapshot', {})

    if not country_id:
        return Response({'code': 400, 'msg': '请指定 country_id'})

    try:
        country = Country.objects.get(id=country_id)
    except Country.DoesNotExist:
        return Response({'code': 404, 'msg': '国家不存在'})

    # 将指标快照整理为可读文本
    lines = []
    display_names = {
        'VIX_level': 'VIX恐慌指数',
        'GDP_growth': 'GDP增长率',
        'CPI': 'CPI通胀率',
        'unemployment': '失业率',
        'term_spread': '期限利差(10Y-2Y)',
        'TED_spread': 'TED利差',
        'stock_return_1y': '股市年化收益率',
        'debt_to_gdp': '政府债务/GDP',
        'current_account': '经常账户余额/GDP',
    }
    for key, info in indicator_snapshot.items():
        name = display_names.get(key, info.get('display_name', key))
        val = info.get('value') if isinstance(info, dict) else info
        unit = info.get('unit', '') if isinstance(info, dict) else ''
        if val is not None:
            lines.append(f"{name}：{val}{unit}")

    indicator_text = '\n'.join(lines)
    prompt = (
        f"你是一位资深金融分析师。请根据以下{country.name}的最新宏观经济指标，"
        f"用通俗易懂的中文分析该国的金融危机风险，给出你的专业判断。"
        f"控制在200字以内，专业但易懂，避免过多术语。\n\n"
        f"指标数据：\n{indicator_text}\n\n"
        f"请直接给出分析，不要重复指标数据。"
    )

    api_key = getattr(settings, 'DEEPSEEK_API_KEY', '')
    if not api_key:
        return Response({'code': 500, 'msg': 'DeepSeek API Key 未配置，请在 settings.py 中设置 DEEPSEEK_API_KEY'})

    try:
        client = OpenAI(api_key=api_key, base_url='https://api.deepseek.com')
        response = client.chat.completions.create(
            model='deepseek-chat',
            messages=[
                {'role': 'user', 'content': prompt},
            ],
            max_tokens=400,
            temperature=0.7,
        )
        analysis_text = response.choices[0].message.content
        return Response({
            'code': 200,
            'data': {
                'analysis': analysis_text,
                'country_name': country.name,
            },
        })
    except Exception as e:
        return Response({'code': 500, 'msg': f'AI 分析请求失败: {str(e)}'})
