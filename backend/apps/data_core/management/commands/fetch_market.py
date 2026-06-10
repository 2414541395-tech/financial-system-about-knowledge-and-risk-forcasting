"""
拉取各国股指日度数据
数据源: 雅虎财经 (通过 chart API 直接请求，绕过 yfinance Ticker 限流)
"""
import math
from django.core.management.base import BaseCommand
from apps.data_core.models import Country, MarketData
from ._yf_utils import fetch_chart_data


INDEX_SYMBOLS = {
    'US': '^GSPC',     # 标普500
    'CN': '000001.SS', # 上证综指
    'JP': '^N225',     # 日经225
    'DE': '^GDAXI',    # 德国DAX
    'GB': '^FTSE',     # 英国富时100
    'KR': '^KS11',     # 韩国KOSPI
    'TH': '^SET.BK',   # 泰国SET
    'ID': '^JKSE',     # 雅加达综合指数
    'BR': '^BVSP',     # 巴西Bovespa
    'RU': 'IMOEX.ME',  # 俄罗斯MOEX
}


class Command(BaseCommand):
    help = '从雅虎财经拉取各国股指日度数据'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=str, default='2000-01-01', help='起始日期')
        parser.add_argument('--end', type=str, default=None, help='结束日期')
        parser.add_argument('--country', type=str, default=None, help='指定国家代码(如US/CN)，不指定则拉取全部')

    def handle(self, *args, **options):
        start = options['start']
        end = options['end']
        country_filter = options.get('country')

        if country_filter:
            countries = Country.objects.filter(code=country_filter.upper())
        else:
            countries = Country.objects.all()

        for country in countries:
            symbol = INDEX_SYMBOLS.get(country.code)
            if not symbol:
                self.stdout.write(f'  跳过 {country.name}: 未配置股指代码')
                continue

            self._fetch_country_index(country, symbol, start, end)

    def _fetch_country_index(self, country, symbol, start, end):
        self.stdout.write(f'  拉取 {country.name}({symbol})...')
        try:
            df = fetch_chart_data(symbol, start, end, retries=3, delay=10)

            if df.empty:
                self.stdout.write(self.style.WARNING(f'    {country.name}: 无数据'))
                return

            created, updated = 0, 0
            for idx, row in df.iterrows():
                record_date = idx.date()

                def _val(v):
                    """NaN 转为 None，避免 MySQL DECIMAL 字段报错"""
                    if v is None or (isinstance(v, float) and math.isnan(v)):
                        return None
                    return v

                obj, is_new = MarketData.objects.update_or_create(
                    country=country,
                    data_type='stock_index',
                    record_date=record_date,
                    defaults={
                        'symbol': symbol,
                        'open_price': _val(row['Open']),
                        'high_price': _val(row['High']),
                        'low_price': _val(row['Low']),
                        'close_price': _val(row['Close']),
                        'volume': int(row['Volume']) if _val(row['Volume']) is not None and row['Volume'] > 0 else None,
                    }
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(f'    {country.name}: 新增{created}, 更新{updated}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'    {country.name} 拉取失败: {e}'))
