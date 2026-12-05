from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm
from .models import Article, Category, Tag


def article_list(request):
    """首页：只展示已发布文章，支持关键词搜索与分类筛选。"""
    articles = (
        Article.objects.filter(status=Article.STATUS_PUBLISHED)
        .select_related("author", "category")
        .prefetch_related("tags")
    )

    keyword = (request.GET.get("q") or "").strip()
    if keyword:
        articles = articles.filter(
            Q(title__icontains=keyword) | Q(summary__icontains=keyword) | Q(body__icontains=keyword)
        )

    category_slug = (request.GET.get("category") or "").strip()
    if category_slug:
        articles = articles.filter(category__slug=category_slug)

    context = {
        "articles": articles,
        "categories": Category.objects.annotate(
            article_count=Count("articles", filter=Q(articles__status=Article.STATUS_PUBLISHED))
        ),
        "tags": Tag.objects.annotate(article_count=Count("articles")),
        "keyword": keyword,
        "current_category": category_slug,
    }
    return render(request, "blog/article_list.html", context)


def article_detail(request, slug):
    """文章详情：阅读量 +1，展示已审核评论，提供评论表单。"""
    article = get_object_or_404(
        Article.objects.select_related("author", "category").prefetch_related("tags", "comments"),
        slug=slug,
    )
    Article.objects.filter(pk=article.pk).update(view_count=F("view_count") + 1)
    article.refresh_from_db(fields=["view_count"])

    return render(
        request,
        "blog/article_detail.html",
        {
            "article": article,
            "comments": article.comments.filter(parent__isnull=True).select_related("author"),
            "form": CommentForm(),
        },
    )


@require_POST
def comment_create(request, slug):
    """提交评论。校验失败时回显错误，不写入数据库。"""
    article = get_object_or_404(Article, slug=slug)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.article = article
        if request.user.is_authenticated:
            comment.author = request.user
        parent_id = request.POST.get("parent_id")
        if parent_id:
            parent = article.comments.filter(pk=parent_id).first()
            if parent is not None:
                comment.parent = parent
        comment.save()
        return redirect(article.get_absolute_url())

    return render(
        request,
        "blog/article_detail.html",
        {
            "article": article,
            "comments": article.comments.filter(parent__isnull=True).select_related("author"),
            "form": form,
        },
        status=400,
    )


def category_detail(request, slug):
    """分类页：展示该分类下的已发布文章。"""
    category = get_object_or_404(Category, slug=slug)
    articles = Article.objects.filter(
        status=Article.STATUS_PUBLISHED, category=category
    ).select_related("author")
    return render(
        request,
        "blog/category_detail.html",
        {"category": category, "articles": articles},
    )
