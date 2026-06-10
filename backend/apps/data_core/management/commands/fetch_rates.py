"""
拉取FRED利率数据（10年期国债、2年期国债、联邦基金利率、TED利差）
数据源: FRED (pandas-datareader)
"""
import pandas_datareader.data as web
from datetime import datetime
from django.core.management.base import BaseCommand
from apps.data_core.models import Country, InterestRate


RATE_SERIES = {
    '10Y': ('DGS10', '10年期国债'),
    '2Y': ('DGS2', '2年期国债'),
    'fed_rate': ('DFEDTARU', '联邦基金利率'),
    'TED_spread': ('TEDRATE', 'TED利差'),
}


class Command(BaseCommand):
    help = '从FRED拉取利率与利差数据'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=str, default='2000-01-01', help='起始日期')
        parser.add_argument('--end', type=str, default=None, help='结束日期')

    def handle(self, *args, **options):
        start = options['start']
        end = options['end'] or datetime.now().strftime('%Y-%m-%d')
        self.stdout.write(f'开始拉取FRED利率数据: {start} ~ {end}')

        us = Country.objects.get(code='US')

        for rate_type, (series_id, label) in RATE_SERIES.items():
            self._fetch_rate(us, rate_type, series_id, label, start, end)

        # 计算期限利差 (10Y - 2Y)
        self._calculate_term_spread(us)

    def _fetch_rate(self, country, rate_type, series_id, label, start, end):
        self.stdout.write(f'  拉取 {label}({series_id})...')
        try:
            df = web.DataReader(series_id, 'fred', start=start, end=end)

            if df.empty:
                self.stdout.write(self.style.WARNING(f'    {label}: 无数据'))
                return

            created, updated = 0, 0
            for idx, row in df.iterrows():
                value = row.iloc[0] if hasattr(row, 'iloc') else row[series_id]
                if value is None or str(value) == 'nan':
                    continue
                record_date = idx.date() if hasattr(idx, 'date') else idx

                obj, is_new = InterestRate.objects.update_or_create(
                    country=country,
                    rate_type=rate_type,
                    record_date=record_date,
                    defaults={'value': float(value)}
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(f'    {label}: 新增{created}, 更新{updated}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'    {label} 失败: {e}'))

    def _calculate_term_spread(self, country):
        """计算10Y-2Y期限利差并存入数据库"""
        self.stdout.write('  计算期限利差...')
        try:
            ten_y = {
                e.record_date: e.value
                for e in InterestRate.objects.filter(country=country, rate_type='10Y')
            }
            two_y = {
                e.record_date: e.value
                for e in InterestRate.objects.filter(country=country, rate_type='2Y')
            }

            dates = set(ten_y.keys()) & set(two_y.keys())
            created, updated = 0, 0

            for d in dates:
                spread = float(ten_y[d]) - float(two_y[d])
                obj, is_new = InterestRate.objects.update_or_create(
                    country=country,
                    rate_type='term_spread',
                    record_date=d,
                    defaults={'value': round(spread, 4)}
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(f'    期限利差: 新增{created}, 更新{updated}')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'    期限利差计算失败: {e}'))
