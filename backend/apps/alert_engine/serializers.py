from rest_framework import serializers
from .models import AlertRecord, AlertConfig


class AlertRecordSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.code', read_only=True)
    flag_emoji = serializers.CharField(source='country.flag_emoji', read_only=True)

    class Meta:
        model = AlertRecord
        fields = [
            'id', 'country', 'country_name', 'country_code', 'flag_emoji',
            'risk_probability', 'risk_level', 'indicator_snapshot',
            'feature_importance', 'model_version', 'alert_date', 'create_time',
        ]


class AlertConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertConfig
        fields = [
            'id', 'indicator_name', 'display_name',
            'threshold_high', 'threshold_low', 'weight',
            'unit', 'is_active',
        ]
