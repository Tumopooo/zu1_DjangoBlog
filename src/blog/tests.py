"""测试用例：模型 8 条 + 视图 6 条 + 表单 4 条，共 18 条。"""
from django.test import TestCase
from django.urls import reverse

from .forms import ArticleForm, CommentForm
from .models import Article, BlogUser, Category, Comment, CommentReaction, Tag


class ModelTests(TestCase):
    """模型层：默认值、自动字段、自关联、约束与删除策略。"""

    def setUp(self):
        self.user = BlogUser.objects.create_user(username="author", password="pwd12345")
        self.category = Category.objects.create(name="Django")
        self.tag = Tag.objects.create(name="教程")

    def test_article_slug_auto_generated(self):
        article = Article.objects.create(title="Hello World", body="x")
        self.assertEqual(article.slug, "hello-world")

    def test_article_slug_unique_on_duplicate_title(self):
        Article.objects.create(title="Same", body="1")
        second = Article.objects.create(title="Same", body="2")
        self.assertEqual(second.slug, "same-2")

    def test_article_default_status_is_draft(self):
        article = Article.objects.create(title="Draft Post", body="x")
        self.assertEqual(article.status, Article.STATUS_DRAFT)
        self.assertIsNone(article.published_at)
        self.assertFalse(article.is_published)

    def test_publishing_sets_published_at(self):
        article = Article.objects.create(
            title="Published", body="x", status=Article.STATUS_PUBLISHED
        )
        self.assertIsNotNone(article.published_at)
        self.assertTrue(article.is_published)

    def test_category_supports_parent_tree(self):
        child = Category.objects.create(name="Django ORM", parent=self.category)
        self.assertEqual(child.parent, self.category)
        self.assertIn(child, self.category.children.all())

    def test_comment_supports_reply(self):
        article = Article.objects.create(title="With Comments", body="x")
        root = Comment.objects.create(article=article, author=self.user, body="第一条")
        reply = Comment.objects.create(article=article, parent=root, body="回复")
        self.assertEqual(reply.parent, root)
        self.assertIn(reply, root.replies.all())

    def test_reaction_unique_per_user_and_comment(self):
        article = Article.objects.create(title="React", body="x")
        comment = Comment.objects.create(article=article, body="c")
        CommentReaction.objects.create(comment=comment, user=self.user, reaction="like")
        with self.assertRaises(Exception):
            CommentReaction.objects.create(comment=comment, user=self.user, reaction="dislike")

    def test_deleting_article_cascades_comments(self):
        article = Article.objects.create(title="Cascade", body="x")
        Comment.objects.create(article=article, body="c1")
        article.delete()
        self.assertEqual(Comment.objects.count(), 0)


class ViewTests(TestCase):
    """视图层：列表、详情、搜索、筛选、评论提交与 404。"""

    def setUp(self):
        self.user = BlogUser.objects.create_user(username="u1", password="pwd12345")
        self.category = Category.objects.create(name="后端")
        self.published = Article.objects.create(
            title="已发布文章", body="正文内容", status=Article.STATUS_PUBLISHED, author=self.user
        )
        self.draft = Article.objects.create(title="草稿文章", body="草稿正文")

    def test_list_page_returns_200(self):
        resp = self.client.get(reverse("blog:article_list"))
        self.assertEqual(resp.status_code, 200)

    def test_list_hides_draft_articles(self):
        resp = self.client.get(reverse("blog:article_list"))
        self.assertContains(resp, "已发布文章")
        self.assertNotContains(resp, "草稿文章")

    def test_search_filters_articles(self):
        resp = self.client.get(reverse("blog:article_list"), {"q": "已发布"})
        self.assertContains(resp, "已发布文章")

    def test_detail_increments_view_count(self):
        url = reverse("blog:article_detail", kwargs={"slug": self.published.slug})
        self.client.get(url)
        self.published.refresh_from_db()
        self.assertEqual(self.published.view_count, 1)

    def test_detail_returns_404_for_unknown_slug(self):
        resp = self.client.get(reverse("blog:article_detail", kwargs={"slug": "not-exist"}))
        self.assertEqual(resp.status_code, 404)

    def test_post_comment_creates_record(self):
        url = reverse("blog:comment_create", kwargs={"slug": self.published.slug})
        resp = self.client.post(url, {"body": "这是一条评论"})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Comment.objects.count(), 1)


class FormTests(TestCase):
    """表单层：校验规则。"""

    def test_comment_rejects_empty_body(self):
        form = CommentForm(data={"body": "   "})
        self.assertFalse(form.is_valid())

    def test_comment_rejects_too_long_body(self):
        form = CommentForm(data={"body": "字" * 501})
        self.assertFalse(form.is_valid())

    def test_comment_accepts_valid_body(self):
        form = CommentForm(data={"body": "正常评论"})
        self.assertTrue(form.is_valid())

    def test_article_rejects_short_title(self):
        form = ArticleForm(data={"title": "ab", "body": "x", "status": "draft"})
        self.assertFalse(form.is_valid())
