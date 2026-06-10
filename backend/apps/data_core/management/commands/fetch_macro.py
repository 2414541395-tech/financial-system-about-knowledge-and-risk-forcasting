"""
拉取世界银行宏观经济数据（GDP增长率、CPI通胀率、失业率）
数据源: 世界银行 API — 直接 requests 调用，绕过系统代理
"""
import requests
from django.core.management.base import BaseCommand
from apps.data_core.models import Country, MacroIndicator

INDICATORS = {
    'GDP_growth': ('NY.GDP.MKTP.KD.ZG', 'GDP增长率'),
    'CPI': ('FP.CPI.TOTL.ZG', 'CPI通胀率'),
    'unemployment': ('SL.UEM.TOTL.ZS', '失业率'),
}

WB_API = 'https://api.worldbank.org/v2/countries/{wb_code}/indicators/{indicator}'
NO_PROXY = {'http': None, 'https': None}  # 系统代理不稳定，直连世界银行 API


def _fetch_wb_json(wb_code, indicator, start_year, end_year):
    """从世界银行 API 拉取数据，返回 [(year, value), ...]"""
    url = WB_API.format(wb_code=wb_code, indicator=indicator)
    params = {
        'format': 'json',
        'per_page': 1000,
        'date': f'{start_year}:{end_year}',
    }
    resp = requests.get(url, params=params, proxies=NO_PROXY, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(f'HTTP {resp.status_code}')
    data = resp.json()
    if not data or len(data) < 2:
        return []
    results = []
    for entry in data[1]:
        val = entry.get('value')
        year = entry.get('date')
        if val is not None and year is not None:
            try:
                results.append((int(year), float(val)))
            except (ValueError, TypeError):
                continue
    return results


class Command(BaseCommand):
    help = '从世界银行 API 拉取宏观经济年度数据（直连，不走代理）'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=int, default=2000, help='起始年份')
        parser.add_argument('--end', type=int, default=2024, help='结束年份')
        parser.add_argument('--country', type=str, default=None, help='指定国家代码')

    def handle(self, *args, **options):
        start_year = options['start']
        end_year = options['end']

        if options.get('country'):
            countries = Country.objects.filter(code=options['country'].upper())
        else:
            countries = Country.objects.all()

        for indicator_key, (wb_code, indicator_label) in INDICATORS.items():
            self.stdout.write(f'\n拉取指标: {indicator_label}({wb_code})')
            self._fetch_indicator(countries, indicator_key, wb_code, start_year, end_year)

    def _fetch_indicator(self, countries, indicator_key, wb_code, start_year, end_year):
        for country in countries:
            if not country.wb_code:
                self.stdout.write(f'  跳过 {country.name}: 未配置世界银行代码')
                continue
            self._fetch_country_indicator(country, indicator_key, wb_code, start_year, end_year)

    def _fetch_country_indicator(self, country, indicator_key, wb_code, start_year, end_year):
        try:
            rows = _fetch_wb_json(country.wb_code, wb_code, start_year, end_year)

            if not rows:
                self.stdout.write(f'  {country.name}: {indicator_key} 无数据')
                return

            created, updated = 0, 0
            for year, value in rows:
                obj, is_new = MacroIndicator.objects.update_or_create(
                    country=country,
                    indicator_name=indicator_key,
                    record_year=year,
                    defaults={
                        'indicator_code': wb_code,
                        'value': value,
                    }
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(f'  {country.name}: {indicator_key} 新增{created}, 更新{updated}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  {country.name} {indicator_key} 失败: {e}'))
