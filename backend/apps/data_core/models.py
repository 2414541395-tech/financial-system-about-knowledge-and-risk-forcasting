from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=100, verbose_name='国家名称')
    code = models.CharField(max_length=10, unique=True, verbose_name='ISO代码')
    region = models.CharField(max_length=50, null=True, blank=True, verbose_name='所属区域')
    wb_code = models.CharField(max_length=10, null=True, blank=True, verbose_name='世界银行国家代码')
    flag_emoji = models.CharField(max_length=10, null=True, blank=True, verbose_name='国旗emoji')

    class Meta:
        managed = False
        db_table = 'country'
        verbose_name = '国家'
        verbose_name_plural = '国家列表'

    def __str__(self):
        return f'{self.flag_emoji or ""} {self.name}'


class MacroIndicator(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, db_column='country_id', verbose_name='国家')
    indicator_name = models.CharField(max_length=50, verbose_name='指标名称')
    indicator_code = models.CharField(max_length=50, null=True, blank=True, verbose_name='原始指标代码')
    value = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='指标数值')
    record_year = models.IntegerField(verbose_name='数据年份')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'macro_indicator'
        verbose_name = '宏观经济指标'
        verbose_name_plural = '宏观经济指标'
        unique_together = (('country', 'indicator_name', 'record_year'),)


class MarketData(models.Model):
    DATA_TYPE_CHOICES = [
        ('stock_index', '股市指数'),
        ('VIX', '恐慌指数'),
        ('exchange_rate', '汇率'),
    ]
    country = models.ForeignKey(Country, on_delete=models.CASCADE, db_column='country_id', verbose_name='国家')
    data_type = models.CharField(max_length=20, verbose_name='数据类型')
    symbol = models.CharField(max_length=30, null=True, blank=True, verbose_name='交易代码')
    open_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, verbose_name='开盘价')
    high_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, verbose_name='最高价')
    low_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, verbose_name='最低价')
    close_price = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, verbose_name='收盘价')
    volume = models.BigIntegerField(null=True, blank=True, verbose_name='成交量')
    record_date = models.DateField(verbose_name='交易日期')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        managed = False
        db_table = 'market_data'
        verbose_name = '金融市场数据'
        verbose_name_plural = '金融市场数据'
        unique_together = (('country', 'data_type', 'record_date'),)


class InterestRate(models.Model):
    RATE_TYPE_CHOICES = [
        ('10Y', '10年期国债'),
        ('2Y', '2年期国债'),
        ('fed_rate', '联邦基金利率'),
        ('TED_spread', 'TED利差'),
        ('term_spread', '期限利差'),
    ]
    country = models.ForeignKey(Country, on_delete=models.CASCADE, db_column='country_id', verbose_name='国家')
    rate_type = models.CharField(max_length=30, verbose_name='利率类型')
    value = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True, verbose_name='利率值(%)')
    record_date = models.DateField(verbose_name='日期')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        managed = False
        db_table = 'interest_rate'
        verbose_name = '利率数据'
        verbose_name_plural = '利率数据'
        unique_together = (('country', 'rate_type', 'record_date'),)


class SystemConfig(models.Model):
    config_key = models.CharField(max_length=100, unique=True, verbose_name='配置键')
    config_value = models.TextField(null=True, blank=True, verbose_name='配置值')
    description = models.CharField(max_length=200, null=True, blank=True, verbose_name='配置说明')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'system_config'
        verbose_name = '系统配置'
        verbose_name_plural = '系统配置'

    def __str__(self):
        return self.config_key
