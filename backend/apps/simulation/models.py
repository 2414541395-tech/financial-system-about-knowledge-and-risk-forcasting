from django.db import models


class SimulationRecord(models.Model):
    base_crisis = models.ForeignKey('knowledge.CrisisEvent', on_delete=models.SET_NULL, db_column='base_crisis_id', null=True, blank=True, verbose_name='基于的历史危机事件')
    shock_country = models.ForeignKey('data_core.Country', on_delete=models.SET_NULL, db_column='shock_country_id', null=True, blank=True, verbose_name='冲击源国家')
    input_params = models.JSONField(null=True, blank=True, verbose_name='用户输入参数')
    output_result = models.JSONField(null=True, blank=True, verbose_name='推演结果')
    propagation_path = models.JSONField(null=True, blank=True, verbose_name='传播路径数据')
    correlation_matrix = models.JSONField(null=True, blank=True, verbose_name='相关系数矩阵')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        managed = False
        db_table = 'simulation_record'
        verbose_name = '模拟推演记录'
        verbose_name_plural = '模拟推演记录'
