"""
拉取世界银行宏观经济数据 — 使用 wbgapi（比直接 requests 更快更稳定）
安装: pip install wbgapi

用法:
  python manage.py fetch_macro_wbgapi
  python manage.py fetch_macro_wbgapi --start 2000 --end 2024
  python manage.py fetch_macro_wbgapi --country CN
"""
import os
os.environ['NO_PROXY'] = '*'
os.environ['no_proxy'] = '*'

import wbgapi as wb
from django.core.management.base import BaseCommand
from apps.data_core.models import Country, MacroIndicator

INDICATORS = {
    'GDP_growth': ('NY.GDP.MKTP.KD.ZG', 'GDP增长率'),
    'CPI': ('FP.CPI.TOTL.ZG', 'CPI通胀率'),
    'unemployment': ('SL.UEM.TOTL.ZS', '失业率'),
}


class Command(BaseCommand):
    help = '使用 wbgapi 从世界银行拉取宏观经济年度数据'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=int, default=2000, help='起始年份')
        parser.add_argument('--end', type=int, default=2024, help='结束年份')
        parser.add_argument('--country', type=str, default=None, help='指定国家代码')

    def handle(self, *args, **options):
        start_year = options['start']
        end_year = options['end']
        years = list(range(start_year, end_year + 1))

        if options.get('country'):
            countries = Country.objects.filter(code=options['country'].upper())
        else:
            countries = Country.objects.all()

        for indicator_key, (wb_code, indicator_label) in INDICATORS.items():
            self.stdout.write(f'\n拉取指标: {indicator_label} ({wb_code})')
            self._fetch_indicator(countries, indicator_key, wb_code, years)

    def _fetch_indicator(self, countries, indicator_key, wb_code, years):
        for country in countries:
            if not country.wb_code:
                self.stdout.write(f'  跳过 {country.name}: 未配置世界银行代码')
                continue
            self._fetch_country(country, indicator_key, wb_code, years)

    def _fetch_country(self, country, indicator_key, wb_code, years):
        try:
            df = wb.data.DataFrame(
                series=wb_code,
                economy=country.wb_code,
                time=years,
                skipBlanks=True,
            )

            if df is None or df.empty:
                self.stdout.write(f'  {country.name}: {indicator_key} 无数据')
                return

            # wbgapi 返回: 1行×N列, index=[国家代码], columns=['YR2000'..'YR2024']
            created, updated = 0, 0

            for col in df.columns:
                year = int(str(col).replace('YR', ''))
                raw = df.iloc[0][col]
                if raw is None:
                    continue
                try:
                    value = float(raw)
                except (ValueError, TypeError):
                    continue

                obj, is_new = MacroIndicator.objects.update_or_create(
                    country=country,
                    indicator_name=indicator_key,
                    record_year=year,
                    defaults={
                        'indicator_code': wb_code,
                        'value': value,
                    },
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(
                f'  {country.name}: {indicator_key} 新增{created}, 更新{updated}'
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  {country.name} {indicator_key} 失败: {e}'))
