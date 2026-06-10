from django.db import models


class AlertRecord(models.Model):
    RISK_LEVEL_CHOICES = [
        ('low', '低风险'),
        ('medium', '中风险'),
        ('high', '高风险'),
        ('critical', '严重'),
    ]
    country = models.ForeignKey('data_core.Country', on_delete=models.CASCADE, db_column='country_id', verbose_name='国家')
    risk_probability = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, verbose_name='危机概率(0-1)')
    risk_level = models.CharField(max_length=20, null=True, blank=True, verbose_name='风险等级')
    indicator_snapshot = models.JSONField(null=True, blank=True, verbose_name='指标快照')
    feature_importance = models.JSONField(null=True, blank=True, verbose_name='特征贡献度排序')
    model_version = models.CharField(max_length=20, null=True, blank=True, verbose_name='模型版本号')
    alert_date = models.DateField(verbose_name='预警日期')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        managed = False
        db_table = 'alert_record'
        verbose_name = '风险预警记录'
        verbose_name_plural = '风险预警记录'


class AlertConfig(models.Model):
    indicator_name = models.CharField(max_length=50, unique=True, verbose_name='指标名称')
    display_name = models.CharField(max_length=100, null=True, blank=True, verbose_name='指标显示名称')
    threshold_high = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='高阈值')
    threshold_low = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name='低阈值')
    weight = models.DecimalField(max_digits=5, decimal_places=4, default=1.0, verbose_name='权重')
    unit = models.CharField(max_length=20, null=True, blank=True, verbose_name='单位')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'alert_config'
        verbose_name = '预警配置'
        verbose_name_plural = '预警配置'

    def __str__(self):
        return self.display_name or self.indicator_name
