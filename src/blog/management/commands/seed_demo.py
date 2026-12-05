"""写入演示数据，便于本地运行与截图。

用法：
    python manage.py seed_demo
"""
from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Article, BlogUser, Category, Comment, Tag


class Command(BaseCommand):
    help = "创建演示用的用户、分类、标签、文章与评论"

    def handle(self, *args, **options):
        admin, created = BlogUser.objects.get_or_create(
            username="admin",
            defaults={"nickname": "组长宋怀海", "email": "admin@example.com", "is_staff": True,
                      "is_superuser": True},
        )
        if created:
            admin.set_password("admin12345")
            admin.save()
            self.stdout.write("创建用户 admin（密码 admin12345）")

        author, created = BlogUser.objects.get_or_create(
            username="wangjiahao", defaults={"nickname": "王嘉豪", "email": "wjh@example.com"}
        )
        if created:
            author.set_password("demo12345")
            author.save()

        root_cat, _ = Category.objects.get_or_create(name="后端开发")
        sub_cat, _ = Category.objects.get_or_create(name="Django ORM", parent=root_cat)
        front_cat, _ = Category.objects.get_or_create(name="前端")

        tag_orm, _ = Tag.objects.get_or_create(name="ORM")
        tag_test, _ = Tag.objects.get_or_create(name="测试")
        tag_git, _ = Tag.objects.get_or_create(name="Git")

        articles = [
            ("djangoblog-setup", "DjangoBlog 二次开发环境搭建", sub_cat, [tag_orm, tag_git],
             "从 Python 虚拟环境、依赖安装到 runserver 跑通，记录最小可运行环境的搭建过程。",
             "1. 创建虚拟环境并激活\n2. 安装 requirements.txt\n3. 迁移数据库\n4. 启动开发服务器"),
            ("data-model", "数据模型设计要点", sub_cat, [tag_orm],
             "梳理 BlogUser、Article、Category、Tag、Comment 五个核心实体及其关系。",
             "分类与评论采用自关联，文章与标签多对多；显式声明索引与删除策略。"),
            ("branch-discipline", "协同开发中的分支纪律", root_cat, [tag_git, tag_test],
             "三层分支模型：master 展厅、develop 车间、成员分支工位。",
             "任何人不直接改 master；合并前先 pull；每次提交说明用前缀标注类型。"),
        ]
        for slug, title, cat, tags, summary, body in articles:
            article, created = Article.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "author": author,
                    "category": cat,
                    "summary": summary,
                    "body": body,
                    "status": Article.STATUS_PUBLISHED,
                    "published_at": timezone.now(),
                },
            )
            if created:
                article.tags.set(tags)
                self.stdout.write("创建文章：%s" % title)

        article = Article.objects.filter(status=Article.STATUS_PUBLISHED).first()
        if article and not article.comments.exists():
            root = Comment.objects.create(article=article, author=author, body="这篇写得很清楚，环境问题确实是最大的坑。")
            Comment.objects.create(article=article, parent=root, author=admin, body="同意，PATH 和代理各踩一次。")
            self.stdout.write("创建示例评论 2 条")

        self.stdout.write(self.style.SUCCESS("演示数据就绪"))
