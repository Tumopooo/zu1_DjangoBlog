from django.urls import path

from . import views

app_name = "blog"

urlpatterns = [
    path("", views.article_list, name="article_list"),
    path("article/<slug:slug>/", views.article_detail, name="article_detail"),
    path("article/<slug:slug>/comment/", views.comment_create, name="comment_create"),
    path("category/<slug:slug>/", views.category_detail, name="category"),
]
