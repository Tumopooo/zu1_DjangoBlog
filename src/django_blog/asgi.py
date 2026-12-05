"""ASGI 入口，供 daphne 等异步服务器使用。"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_blog.settings")

application = get_asgi_application()
