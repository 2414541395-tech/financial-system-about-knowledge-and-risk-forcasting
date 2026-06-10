"""
每日自动预警预测命令
用法: python manage.py auto_alert
对所有国家执行预警预测，结果存入 alert_record 表。
"""
from datetime import date

from django.core.management.base import BaseCommand
from apps.data_core.models import Country
from apps.alert_engine.models import AlertRecord
from apps.alert_engine.ml_model.predict import predict_country


class Command(BaseCommand):
    help = '每日自动对所有国家执行预警预测，结果存入 alert_record'

    def handle(self, *args, **options):
        countries = Country.objects.all()
        today = date.today()

        self.stdout.write(f'========== 自动预警预测 ({today.isoformat()}) ==========')
        self.stdout.write(f'共 {len(countries)} 个国家\n')

        success_count = 0
        skip_count = 0
        fail_count = 0

        for country in countries:
            # 跳过今日已有记录的国家（幂等性）
            existing = AlertRecord.objects.filter(
                country=country, alert_date=today
            ).exists()
            if existing:
                self.stdout.write(
                    self.style.WARNING(f'  [{country.code}] 今日已有预警记录，跳过')
                )
                skip_count += 1
                continue

            try:
                result = predict_country(country.id)
                AlertRecord.objects.create(
                    country_id=country.id,
                    risk_probability=result['probability'],
                    risk_level=result['risk_level'],
                    indicator_snapshot=result['indicator_snapshot'],
                    feature_importance=result['feature_importance'],
                    model_version=result['model_version'],
                    alert_date=today,
                )
                self.stdout.write(
                    f'  [{country.code}] {country.name}: '
                    f'概率={result["probability"]:.2%}, '
                    f'等级={result["risk_level"]}'
                )
                success_count += 1
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'  [{country.code}] {country.name}: 失败 - {e}')
                )
                fail_count += 1

        self.stdout.write('\n========== 完成 ==========')
        self.stdout.write(
            f'成功: {success_count}, 跳过(已有): {skip_count}, 失败: {fail_count}'
        )
