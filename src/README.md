# src · zu1_DjangoBlog 二次开发最小可运行版

第 1 组《软件工程及方法学》T03 大作业。基于开源项目 DjangoBlog 的架构骨架，
实现「浏览—检索—分类—评论—后台」最小闭环。

## 环境

- Python 3.10+
- Django 4.2 LTS（见 `requirements.txt`）
- 数据库：SQLite（开发默认，无需额外安装）

## 快速开始

```bash
cd src
python -m venv .venv
.venv/Scripts/activate            # Windows；Linux/macOS 用 source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # 可选：灌入 3 篇演示文章与 2 条评论
python manage.py runserver 127.0.0.1:8848
```

| 地址 | 说明 |
| --- | --- |
| `/` | 文章列表（搜索、分类、标签） |
| `/article/<slug>/` | 文章详情（阅读量、评论） |
| `/category/<slug>/` | 分类页 |
| `/admin/` | 后台，账号 `admin` / `admin12345`（仅演示） |

## 测试

```bash
python manage.py test blog -v 2
```

当前 18 条用例全部通过（模型 8、视图 6、表单 4）。

## 目录结构

```text
src/
├── manage.py
├── requirements.txt
├── django_blog/            项目配置
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
└── blog/                   业务应用
    ├── models.py           6 个模型
    ├── views.py            4 个视图
    ├── forms.py            2 个表单
    ├── admin.py            后台注册
    ├── urls.py
    ├── tests.py            18 条用例
    ├── migrations/
    ├── management/commands/seed_demo.py
    └── templates/blog/     4 个模板
```

## 相关文档

| 文档 | 说明 |
| --- | --- |
| `doc/界面设计说明书.md` | 页面清单与线框 |
| `doc/数据模型设计文档.md` | 字段、索引、删除策略 |
| `doc/泛读报告-架构建模.md` | 架构链路与六件一致 |
| `doc/质量分析报告与编码规范.md` | 质量度量与编码约定 |
| `doc/维护报告.md` | 优化、测试、维护计划 |

## 注意

- `db.sqlite3`、`.venv/`、`__pycache__/` 已在根目录 `.gitignore` 中排除，不要提交。
- 演示账号密码仅用于本地，**不要用于任何线上环境**。
