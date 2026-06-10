import json

from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.admin_panel.auth import admin_required
from .models import CrisisEvent, KnowledgeArticle
from .serializers import (
    CrisisEventSerializer,
    KnowledgeArticleListSerializer,
    KnowledgeArticleDetailSerializer,
    KnowledgeArticleWriteSerializer,
)

ARTICLE_TYPE_MAP = {
    'cause': '成因分析',
    'response': '应对措施',
    'case_study': '案例研究',
    'timeline': '时间线梳理',
    'lesson': '经验教训',
}


# ============================================================
#  用户端 API
# ============================================================

@api_view(['GET'])
def article_list(request):
    """
    GET /api/knowledge/articles/
    Query params: type, crisis_id, search, page, page_size
    """
    qs = KnowledgeArticle.objects.select_related('crisis_event').filter(is_published=True)

    article_type = request.GET.get('type', '')
    crisis_id = request.GET.get('crisis_id', '')
    search = request.GET.get('search', '')

    if article_type:
        qs = qs.filter(article_type=article_type)
    if crisis_id and crisis_id.isdigit():
        qs = qs.filter(crisis_event_id=int(crisis_id))
    if search:
        qs = qs.filter(title__icontains=search)

    qs = qs.order_by('-sort_order', '-create_time')

    # 分页
    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
    except ValueError:
        page, page_size = 1, 10

    total = qs.count()
    start = (page - 1) * page_size
    articles = qs[start:start + page_size]

    data = KnowledgeArticleListSerializer(articles, many=True).data

    return Response({
        'code': 200,
        'data': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'articles': data,
        },
    })


@api_view(['GET'])
def article_detail(request, pk):
    """
    GET /api/knowledge/articles/{id}/
    返回文章详情，同时增加浏览次数
    """
    try:
        article = KnowledgeArticle.objects.select_related('crisis_event').get(pk=pk)
    except KnowledgeArticle.DoesNotExist:
        return Response({'code': 404, 'msg': '文章不存在'})

    # 浏览次数 +1
    article.view_count = article.view_count + 1
    article.save(update_fields=['view_count'])

    data = KnowledgeArticleDetailSerializer(article).data

    return Response({'code': 200, 'data': data})


# ============================================================
#  管理端 API
# ============================================================

@api_view(['GET', 'POST'])
@csrf_exempt
@admin_required
def admin_article_list(request):
    """
    GET  /api/admin/knowledge/articles/    — 管理端列表（含草稿）
    POST /api/admin/knowledge/articles/    — 新建文章
    """
    if request.method == 'GET':
        qs = KnowledgeArticle.objects.select_related('crisis_event').all()

        article_type = request.GET.get('type', '')
        is_published = request.GET.get('is_published', '')
        search = request.GET.get('search', '')

        if article_type:
            qs = qs.filter(article_type=article_type)
        if is_published != '' and is_published is not None:
            qs = qs.filter(is_published=is_published in ('1', 'true', 'True'))
        if search:
            qs = qs.filter(title__icontains=search)

        qs = qs.order_by('-sort_order', '-create_time')

        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 10))
        except ValueError:
            page, page_size = 1, 10

        total = qs.count()
        start = (page - 1) * page_size
        articles = qs[start:start + page_size]

        data = KnowledgeArticleListSerializer(articles, many=True).data

        return Response({
            'code': 200,
            'data': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'articles': data,
            },
        })

    elif request.method == 'POST':
        serializer = KnowledgeArticleWriteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'code': 400, 'msg': '参数校验失败', 'errors': serializer.errors})

        article = serializer.save()
        return Response({
            'code': 200,
            'msg': '文章创建成功',
            'data': KnowledgeArticleDetailSerializer(article).data,
        })


@api_view(['GET', 'PUT', 'DELETE'])
@csrf_exempt
@admin_required
def admin_article_detail(request, pk):
    """
    GET    /api/admin/knowledge/articles/{id}/  — 文章详情（编辑用）
    PUT    /api/admin/knowledge/articles/{id}/  — 更新文章
    DELETE /api/admin/knowledge/articles/{id}/  — 删除文章
    """
    try:
        article = KnowledgeArticle.objects.select_related('crisis_event').get(pk=pk)
    except KnowledgeArticle.DoesNotExist:
        return Response({'code': 404, 'msg': '文章不存在'})

    if request.method == 'GET':
        data = KnowledgeArticleDetailSerializer(article).data
        return Response({'code': 200, 'data': data})

    elif request.method == 'PUT':
        serializer = KnowledgeArticleWriteSerializer(article, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({'code': 400, 'msg': '参数校验失败', 'errors': serializer.errors})

        serializer.save()
        return Response({
            'code': 200,
            'msg': '文章更新成功',
            'data': KnowledgeArticleDetailSerializer(article).data,
        })

    elif request.method == 'DELETE':
        article.delete()
        return Response({'code': 200, 'msg': '文章已删除'})


# ============================================================
#  危机事件 API（供模拟推演和知识库使用）
# ============================================================

@api_view(['GET'])
def crisis_event_list(request):
    """GET /api/knowledge/crisis-events/"""
    events = CrisisEvent.objects.all().order_by('-start_date')
    data = CrisisEventSerializer(events, many=True).data
    return Response({'code': 200, 'data': data})
