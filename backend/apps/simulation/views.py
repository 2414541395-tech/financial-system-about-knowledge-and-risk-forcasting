from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.knowledge.models import CrisisEvent
from apps.knowledge.serializers import CrisisEventSerializer
from .engine import SimulationEngine
from .models import SimulationRecord
from .serializers import SimulationRecordSerializer


@api_view(['GET'])
def crisis_events(request):
    """GET /api/simulation/crisis-events/ — 可选历史危机事件列表"""
    events = CrisisEvent.objects.all().order_by('-start_date')
    data = CrisisEventSerializer(events, many=True).data
    return Response({'code': 200, 'data': data})


@api_view(['GET'])
def correlation_matrix(request):
    """
    GET /api/simulation/correlation-matrix/?crisis_id=3
    返回全球市场相关性矩阵
    """
    crisis_id = request.GET.get('crisis_id', '')
    engine = SimulationEngine()

    if crisis_id and crisis_id.isdigit():
        corr_data = engine.load_correlation_matrix(int(crisis_id))
    else:
        corr_data = engine.load_correlation_matrix()

    if crisis_id and crisis_id.isdigit():
        try:
            crisis = CrisisEvent.objects.get(id=int(crisis_id))
            corr_data['crisis_name'] = crisis.name
        except CrisisEvent.DoesNotExist:
            corr_data['crisis_name'] = '默认（全历史数据）'
    else:
        corr_data['crisis_name'] = '默认（全历史数据）'

    return Response({'code': 200, 'data': corr_data})


@api_view(['POST'])
def run_simulation(request):
    """
    POST /api/simulation/run/
    Body: {
        "base_crisis_id": 3,
        "shock_country_id": 1,
        "custom_params": {
            "gdp_shock": -5.0,
            "rate_change": 2.0,
            "vix_spike": 40.0
        }
    }
    """
    base_crisis_id = request.data.get('base_crisis_id')
    shock_country_id = request.data.get('shock_country_id')
    custom_params = request.data.get('custom_params', {})

    if not shock_country_id:
        return Response({'code': 400, 'msg': '请选择冲击源国家'})

    engine = SimulationEngine()
    result = engine.run_simulation(
        base_crisis_id=base_crisis_id,
        shock_country_id=int(shock_country_id),
        custom_params=custom_params,
    )

    # attach crisis name if specified
    if base_crisis_id:
        try:
            crisis = CrisisEvent.objects.get(id=base_crisis_id)
            result['base_crisis'] = {'id': crisis.id, 'name': crisis.name}
        except CrisisEvent.DoesNotExist:
            result['base_crisis'] = None
    else:
        result['base_crisis'] = None

    return Response({'code': 200, 'data': result})


@api_view(['POST'])
def save_simulation(request):
    """
    POST /api/simulation/save/
    保存推演结果到数据库
    Body: 与 run 接口返回的 data 结构一致，外加可选的 base_crisis_id / shock_country_id
    """
    data = request.data

    record = SimulationRecord.objects.create(
        base_crisis_id=data.get('base_crisis_id') or data.get('base_crisis', {}).get('id'),
        shock_country_id=data.get('shock_country_id') or data.get('shock_source', {}).get('id'),
        input_params=data.get('input_params') or {},
        output_result=data.get('results') or data.get('output_result') or [],
        propagation_path=data.get('propagation_path') or {},
        correlation_matrix=data.get('correlation_matrix') or {},
    )

    return Response({
        'code': 200,
        'msg': '推演结果已保存',
        'data': SimulationRecordSerializer(record).data,
    })


@api_view(['GET'])
def simulation_history(request):
    """
    GET /api/simulation/history/?page=1&page_size=10
    """
    qs = SimulationRecord.objects.select_related('base_crisis', 'shock_country').order_by('-create_time')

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
            'records': SimulationRecordSerializer(records, many=True).data,
        },
    })
