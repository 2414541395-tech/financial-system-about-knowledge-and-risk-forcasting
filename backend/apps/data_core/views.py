from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Country, MacroIndicator, MarketData, InterestRate
from .serializers import CountrySerializer

INDICATOR_TYPES = [
    {'key': 'GDP_growth', 'label': 'GDP增长率', 'unit': '%', 'source': '世界银行', 'frequency': '年度'},
    {'key': 'CPI', 'label': 'CPI通胀率', 'unit': '%', 'source': '世界银行', 'frequency': '年度'},
    {'key': 'unemployment', 'label': '失业率', 'unit': '%', 'source': '世界银行', 'frequency': '年度'},
    {'key': 'stock_index', 'label': '股市指数', 'unit': '点', 'source': '雅虎财经', 'frequency': '日度'},
    {'key': 'VIX', 'label': '恐慌指数VIX', 'unit': '', 'source': 'CBOE/雅虎财经', 'frequency': '日度'},
    {'key': 'term_spread', 'label': '期限利差(10Y-2Y)', 'unit': '%', 'source': 'FRED', 'frequency': '日度'},
]


@api_view(['GET'])
def country_list(request):
    countries = Country.objects.all()
    data = CountrySerializer(countries, many=True).data
    return Response({'code': 200, 'data': data})


@api_view(['GET'])
def indicator_types(request):
    return Response({'code': 200, 'data': INDICATOR_TYPES})


@api_view(['GET'])
def macro_data(request):
    """
    GET /api/data/macro/?country_ids=1,2&indicator=GDP_growth&start_year=2000&end_year=2024
    """
    country_ids = request.GET.get('country_ids', '')
    indicator = request.GET.get('indicator', '')
    start_year = request.GET.get('start_year', '')
    end_year = request.GET.get('end_year', '')

    qs = MacroIndicator.objects.select_related('country').all()

    if country_ids:
        ids = [int(x) for x in country_ids.split(',') if x.strip().isdigit()]
        qs = qs.filter(country_id__in=ids)
    if indicator:
        qs = qs.filter(indicator_name=indicator)
    if start_year:
        qs = qs.filter(record_year__gte=int(start_year))
    if end_year:
        qs = qs.filter(record_year__lte=int(end_year))

    qs = qs.order_by('country_id', 'record_year')

    data = [
        {
            'country_id': m.country_id,
            'country_name': m.country.name,
            'flag_emoji': m.country.flag_emoji,
            'year': m.record_year,
            'value': float(m.value) if m.value else None,
        }
        for m in qs
    ]
    return Response({'code': 200, 'data': data})


@api_view(['GET'])
def market_data(request):
    """
    GET /api/data/market/?country_ids=1,2&type=stock_index&start=2024-01-01&end=2024-12-31
    """
    country_ids = request.GET.get('country_ids', '')
    data_type = request.GET.get('type', '')
    start = request.GET.get('start', '')
    end = request.GET.get('end', '')

    qs = MarketData.objects.select_related('country').all()

    if country_ids:
        ids = [int(x) for x in country_ids.split(',') if x.strip().isdigit()]
        qs = qs.filter(country_id__in=ids)
    if data_type:
        qs = qs.filter(data_type=data_type)
    if start:
        qs = qs.filter(record_date__gte=start)
    if end:
        qs = qs.filter(record_date__lte=end)

    qs = qs.order_by('country_id', 'record_date')

    data = [
        {
            'country_id': m.country_id,
            'country_name': m.country.name,
            'flag_emoji': m.country.flag_emoji,
            'data_type': m.data_type,
            'symbol': m.symbol,
            'close_price': float(m.close_price) if m.close_price else None,
            'open_price': float(m.open_price) if m.open_price else None,
            'high_price': float(m.high_price) if m.high_price else None,
            'low_price': float(m.low_price) if m.low_price else None,
            'volume': m.volume,
            'record_date': m.record_date.isoformat() if m.record_date else None,
        }
        for m in qs
    ]
    return Response({'code': 200, 'data': data})


@api_view(['GET'])
def timeseries_data(request):
    """
    GET /api/data/timeseries/?country_id=1&indicators=VIX,term_spread&start=2024-01-01&end=2024-12-31
    """
    country_id = request.GET.get('country_id', '')
    indicators = request.GET.get('indicators', '')
    start = request.GET.get('start', '')
    end = request.GET.get('end', '')

    if not country_id:
        return Response({'code': 400, 'msg': '请指定country_id'})

    country = Country.objects.filter(id=int(country_id)).first()
    if not country:
        return Response({'code': 404, 'msg': '国家不存在'})

    indicator_list = [x.strip() for x in indicators.split(',') if x.strip()] if indicators else []
    result = {
        'country': {'id': country.id, 'name': country.name, 'code': country.code, 'flag_emoji': country.flag_emoji},
        'series': {},
    }

    for ind in indicator_list:
        if ind in ('VIX', 'stock_index'):
            qs = MarketData.objects.filter(country_id=int(country_id), data_type=ind).order_by('record_date')
            if start:
                qs = qs.filter(record_date__gte=start)
            if end:
                qs = qs.filter(record_date__lte=end)
            dates = [m.record_date.isoformat() for m in qs]
            values = [float(m.close_price) if m.close_price else None for m in qs]

        elif ind == 'term_spread':
            qs = InterestRate.objects.filter(country_id=int(country_id), rate_type='term_spread').order_by('record_date')
            if start:
                qs = qs.filter(record_date__gte=start)
            if end:
                qs = qs.filter(record_date__lte=end)
            dates = [r.record_date.isoformat() for r in qs]
            values = [float(r.value) if r.value else None for r in qs]
        else:
            continue

        if dates:
            result['series'][ind] = {'dates': dates, 'values': values}

    return Response({'code': 200, 'data': result})
