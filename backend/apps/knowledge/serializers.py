from rest_framework import serializers
from .models import CrisisEvent, KnowledgeArticle


class CrisisEventSerializer(serializers.ModelSerializer):
    severity_color = serializers.CharField(source='color_code', read_only=True)

    class Meta:
        model = CrisisEvent
        fields = [
            'id', 'name', 'short_name', 'start_date', 'end_date',
            'peak_date', 'countries_involved', 'trigger_event',
            'description', 'cause', 'response', 'impact',
            'severity_level', 'severity_color', 'color_code',
            'create_time', 'update_time',
        ]


class CrisisEventBriefSerializer(serializers.ModelSerializer):
    """知识库列表/详情中嵌套的危机事件简要信息"""
    severity_color = serializers.CharField(source='color_code', read_only=True)

    class Meta:
        model = CrisisEvent
        fields = [
            'id', 'name', 'short_name', 'start_date', 'end_date',
            'severity_level', 'severity_color',
        ]


class KnowledgeArticleListSerializer(serializers.ModelSerializer):
    crisis_event = CrisisEventBriefSerializer(read_only=True)
    article_type_label = serializers.CharField(source='get_article_type_display', read_only=True)
    has_video = serializers.SerializerMethodField()

    class Meta:
        model = KnowledgeArticle
        fields = [
            'id', 'title', 'summary', 'cover_image', 'bv_code',
            'article_type', 'article_type_label', 'has_video',
            'crisis_event', 'is_published', 'view_count',
            'sort_order', 'create_time', 'update_time',
        ]

    def get_has_video(self, obj):
        return bool(obj.bv_code and obj.bv_code.strip())


class KnowledgeArticleDetailSerializer(serializers.ModelSerializer):
    crisis_event = CrisisEventBriefSerializer(read_only=True)
    article_type_label = serializers.CharField(source='get_article_type_display', read_only=True)
    has_video = serializers.SerializerMethodField()

    class Meta:
        model = KnowledgeArticle
        fields = [
            'id', 'title', 'summary', 'content', 'cover_image',
            'bv_code', 'article_type', 'article_type_label', 'has_video',
            'crisis_event', 'is_published', 'view_count',
            'sort_order', 'create_time', 'update_time',
        ]

    def get_has_video(self, obj):
        return bool(obj.bv_code and obj.bv_code.strip())


class KnowledgeArticleWriteSerializer(serializers.ModelSerializer):
    """管理端新建/编辑使用的序列化器"""

    class Meta:
        model = KnowledgeArticle
        fields = [
            'id', 'crisis_event', 'title', 'summary', 'content',
            'cover_image', 'bv_code', 'article_type',
            'is_published', 'sort_order',
        ]
