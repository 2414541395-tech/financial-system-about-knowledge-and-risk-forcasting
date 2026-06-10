"""
拉取VIX恐慌指数数据
数据源: FRED (VIXCLS) — 比雅虎财经稳定，国内直连可用
"""
import pandas_datareader.data as web
from datetime import datetime
from django.core.management.base import BaseCommand
from apps.data_core.models import Country, MarketData


class Command(BaseCommand):
    help = '从FRED拉取VIX恐慌指数 (VIXCLS)'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=str, default='2000-01-01', help='起始日期')
        parser.add_argument('--end', type=str, default=None, help='结束日期')

    def handle(self, *args, **options):
        start = options['start']
        end = options['end'] or datetime.now().strftime('%Y-%m-%d')
        self.stdout.write(f'开始拉取VIX数据 (FRED VIXCLS): {start} ~ {end}')

        try:
            df = web.DataReader('VIXCLS', 'fred', start=start, end=end)

            if df.empty:
                self.stdout.write(self.style.WARNING('未获取到VIX数据'))
                return

            us = Country.objects.get(code='US')
            created, updated = 0, 0

            for idx, row in df.iterrows():
                value = row.iloc[0] if hasattr(row, 'iloc') else row['VIXCLS']
                if value is None or str(value) == 'nan':
                    continue

                record_date = idx.date() if hasattr(idx, 'date') else idx
                obj, is_new = MarketData.objects.update_or_create(
                    country=us,
                    data_type='VIX',
                    record_date=record_date,
                    defaults={
                        'symbol': 'VIXCLS',
                        'close_price': float(value),
                    }
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

            self.stdout.write(self.style.SUCCESS(f'VIX数据拉取完成: 新增{created}, 更新{updated}'))

        except Country.DoesNotExist:
            self.stdout.write(self.style.ERROR('未找到美国(US)国家记录，请先执行init_data.sql'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'拉取失败: {e}'))
