"""
统一数据拉取调度脚本，一次性拉取所有数据源
"""
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = '一键拉取所有数据源（VIX + 股指 + 宏观 + 利率）'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=str, default='2000-01-01', help='起始日期')
        parser.add_argument('--end', type=str, default=None, help='结束日期')
        parser.add_argument('--skip', type=str, default='', help='跳过的数据源(逗号分隔: vix,market,macro,rates)')

    def handle(self, *args, **options):
        start = options['start']
        end = options['end']
        skip = set(s.strip() for s in options['skip'].split(',') if s.strip())

        commands = [
            ('vix', 'fetch_vix', 'VIX恐慌指数'),
            ('market', 'fetch_market', '各国股指'),
            ('macro', 'fetch_macro', '宏观经济数据'),
            ('rates', 'fetch_rates', '利率数据'),
        ]

        for key, cmd, label in commands:
            if key in skip:
                self.stdout.write(self.style.WARNING(f'跳过: {label}'))
                continue

            self.stdout.write(f'\n{"=" * 50}')
            self.stdout.write(f'  开始拉取: {label}')
            self.stdout.write(f'{"=" * 50}')

            try:
                cmd_kwargs = {}
                if key == 'macro':
                    cmd_kwargs = {'start': int(start[:4]), 'end': int(end[:4]) if end else 2024}
                else:
                    cmd_kwargs = {'start': start}
                    if end:
                        cmd_kwargs['end'] = end

                call_command(cmd, **cmd_kwargs)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'{label} 拉取出错: {e}'))

        self.stdout.write(self.style.SUCCESS('\n所有数据拉取完成'))
