from django import forms

from .models import Article, Comment


class CommentForm(forms.ModelForm):
    """评论表单。校验非空与长度，避免空评论入库。"""

    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "写下你的评论…", "maxlength": 500}
            )
        }
        labels = {"body": "评论"}

    def clean_body(self):
        body = (self.cleaned_data.get("body") or "").strip()
        if not body:
            raise forms.ValidationError("评论内容不能为空")
        if len(body) > 500:
            raise forms.ValidationError("评论内容不能超过 500 字")
        return body


class ArticleForm(forms.ModelForm):
    """文章表单，供后台与测试使用。"""

    class Meta:
        model = Article
        fields = ["title", "summary", "body", "category", "tags", "status"]

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if len(title) < 3:
            raise forms.ValidationError("标题至少 3 个字符")
        return title
