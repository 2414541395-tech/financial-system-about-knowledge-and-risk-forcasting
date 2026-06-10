from django.db import models


class CrisisEvent(models.Model):
    name = models.CharField(max_length=200, verbose_name='事件全称')
    short_name = models.CharField(max_length=100, null=True, blank=True, verbose_name='简称')
    start_date = models.DateField(verbose_name='开始日期')
    end_date = models.DateField(verbose_name='结束日期')
    peak_date = models.DateField(null=True, blank=True, verbose_name='危机顶峰日期')
    countries_involved = models.JSONField(null=True, blank=True, verbose_name='涉及国家ID列表')
    trigger_event = models.TextField(null=True, blank=True, verbose_name='触发事件描述')
    description = models.TextField(null=True, blank=True, verbose_name='事件概述')
    cause = models.TextField(null=True, blank=True, verbose_name='成因分析')
    response = models.TextField(null=True, blank=True, verbose_name='应对措施')
    impact = models.TextField(null=True, blank=True, verbose_name='影响范围与程度')
    severity_level = models.IntegerField(default=1, verbose_name='严重程度(1-5)')
    color_code = models.CharField(max_length=20, default='#ff4757', verbose_name='展示颜色')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'crisis_event'
        verbose_name = '危机事件'
        verbose_name_plural = '危机事件'

    def __str__(self):
        return self.name


class KnowledgeArticle(models.Model):
    ARTICLE_TYPE_CHOICES = [
        ('cause', '成因分析'),
        ('response', '应对措施'),
        ('case_study', '案例研究'),
        ('timeline', '时间线梳理'),
        ('lesson', '经验教训'),
    ]
    crisis_event = models.ForeignKey(CrisisEvent, on_delete=models.SET_NULL, db_column='crisis_event_id', null=True, blank=True, verbose_name='关联危机事件')
    title = models.CharField(max_length=200, verbose_name='文章标题')
    summary = models.CharField(max_length=500, null=True, blank=True, verbose_name='文章摘要')
    content = models.TextField(null=True, blank=True, verbose_name='富文本内容(HTML)')
    cover_image = models.CharField(max_length=500, null=True, blank=True, verbose_name='封面图URL')
    bv_code = models.CharField(max_length=20, null=True, blank=True, verbose_name='B站视频BV号')
    article_type = models.CharField(max_length=30, default='case_study', verbose_name='文章类型')
    is_published = models.BooleanField(default=False, verbose_name='是否发布')
    view_count = models.IntegerField(default=0, verbose_name='浏览次数')
    sort_order = models.IntegerField(default=0, verbose_name='排序权重')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    update_time = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'knowledge_article'
        verbose_name = '知识库文章'
        verbose_name_plural = '知识库文章'

    def __str__(self):
        return self.title
