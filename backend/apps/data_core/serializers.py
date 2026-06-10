from rest_framework import serializers
from .models import Country, MacroIndicator, MarketData, InterestRate


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['id', 'name', 'code', 'region', 'wb_code', 'flag_emoji']


class MacroIndicatorSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.code', read_only=True)
    flag_emoji = serializers.CharField(source='country.flag_emoji', read_only=True)

    class Meta:
        model = MacroIndicator
        fields = ['id', 'country_id', 'country_name', 'country_code', 'flag_emoji',
                  'indicator_name', 'indicator_code', 'value', 'record_year']


class MarketDataSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.code', read_only=True)
    flag_emoji = serializers.CharField(source='country.flag_emoji', read_only=True)

    class Meta:
        model = MarketData
        fields = ['id', 'country_id', 'country_name', 'country_code', 'flag_emoji',
                  'data_type', 'symbol', 'open_price', 'high_price', 'low_price',
                  'close_price', 'volume', 'record_date']


class InterestRateSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.code', read_only=True)

    class Meta:
        model = InterestRate
        fields = ['id', 'country_id', 'country_name', 'country_code',
                  'rate_type', 'value', 'record_date']


class CountryRiskSerializer(serializers.Serializer):
    """首页风险概况 — 按国家聚合"""
    id = serializers.IntegerField()
    name = serializers.CharField()
    code = serializers.CharField()
    flag_emoji = serializers.CharField()
    risk_level = serializers.CharField()
    risk_probability = serializers.FloatField()
