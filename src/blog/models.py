"""DjangoBlog 二次开发的数据模型。

设计依据见 doc/数据模型设计文档.md：
- 用户、分类、标签、文章、评论、评论互动六个核心实体；
- 分类与评论自关联，文章与标签多对多；
- 显式声明索引、默认值与删除策略。
"""
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class BlogUser(AbstractUser):
    """博客用户。继承 AbstractUser，额外记录昵称、头像与简介。"""

    nickname = models.CharField("昵称", max_length=50, blank=True, default="")
    avatar = models.URLField("头像地址", blank=True, default="")
    bio = models.TextField("个人简介", blank=True, default="")

    class Meta:
        verbose_name = "博客用户"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.nickname or self.username


class Category(models.Model):
    """文章分类，支持 parent 自关联形成树状层级。"""

    name = models.CharField("分类名", max_length=50, unique=True)
    slug = models.SlugField("别名", max_length=60, unique=True, blank=True)
    parent = models.ForeignKey(
        "self",
        verbose_name="上级分类",
        null=True,
        blank=True,
        related_name="children",
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "分类"
        verbose_name_plural = verbose_name
        ordering = ["name"]
        indexes = [models.Index(fields=["parent", "name"], name="idx_category_parent_name")]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "category-%s" % timezone.now().timestamp()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("blog:category", kwargs={"slug": self.slug})


class Tag(models.Model):
    """文章标签，与文章多对多。"""

    name = models.CharField("标签名", max_length=40, unique=True)
    slug = models.SlugField("别名", max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "标签"
        verbose_name_plural = verbose_name
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "tag-%s" % timezone.now().timestamp()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Article(models.Model):
    """博客文章。"""

    STATUS_DRAFT = "draft"
    STATUS_PUBLISHED = "published"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "草稿"),
        (STATUS_PUBLISHED, "已发布"),
    ]

    title = models.CharField("标题", max_length=200)
    slug = models.SlugField("别名", max_length=220, unique=True, blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="作者",
        null=True,
        blank=True,
        related_name="articles",
        on_delete=models.SET_NULL,
    )
    category = models.ForeignKey(
        Category,
        verbose_name="分类",
        null=True,
        blank=True,
        related_name="articles",
        on_delete=models.SET_NULL,
    )
    tags = models.ManyToManyField(Tag, verbose_name="标签", blank=True, related_name="articles")
    summary = models.CharField("摘要", max_length=300, blank=True, default="")
    body = models.TextField("正文", default="")
    status = models.CharField("状态", max_length=12, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    view_count = models.PositiveIntegerField("阅读量", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    published_at = models.DateTimeField("发布时间", null=True, blank=True)

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-published_at"], name="idx_article_status_pub"),
            models.Index(fields=["-created_at"], name="idx_article_created"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "article-%s" % timezone.now().strftime("%Y%m%d%H%M%S")
            slug, idx = base, 1
            while Article.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                idx += 1
                slug = "%s-%d" % (base, idx)
            self.slug = slug
        if self.status == self.STATUS_PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog:article_detail", kwargs={"slug": self.slug})

    @property
    def is_published(self):
        return self.status == self.STATUS_PUBLISHED


class Comment(models.Model):
    """文章评论，支持 parent 自关联实现楼中楼。"""

    article = models.ForeignKey(
        Article, verbose_name="文章", related_name="comments", on_delete=models.CASCADE
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="评论人",
        null=True,
        blank=True,
        related_name="comments",
        on_delete=models.SET_NULL,
    )
    parent = models.ForeignKey(
        "self",
        verbose_name="父评论",
        null=True,
        blank=True,
        related_name="replies",
        on_delete=models.CASCADE,
    )
    body = models.TextField("评论内容")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "评论"
        verbose_name_plural = verbose_name
        ordering = ["created_at"]
        indexes = [models.Index(fields=["article", "created_at"], name="idx_comment_article_time")]

    def __str__(self):
        return "%s: %s" % (self.author or "匿名", self.body[:20])


class CommentReaction(models.Model):
    """评论互动（点赞等），同一用户对同一评论只保留一种反应。"""

    REACTION_CHOICES = [("like", "赞"), ("dislike", "踩")]

    comment = models.ForeignKey(
        Comment, verbose_name="评论", related_name="reactions", on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="用户",
        related_name="reactions",
        on_delete=models.CASCADE,
    )
    reaction = models.CharField("反应", max_length=10, choices=REACTION_CHOICES, default="like")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "评论互动"
        verbose_name_plural = verbose_name
        constraints = [
            models.UniqueConstraint(fields=["comment", "user"], name="uniq_reaction_comment_user")
        ]

    def __str__(self):
        return "%s %s" % (self.user, self.get_reaction_display())
