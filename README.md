# 权限管理系统 (Permission System)

一个基于 **FastAPI + SQLite** 的 RBAC 权限管理系统，包含完整的用户、角色、权限、菜单、组织架构、数据字典、审计日志与审批工作流模块。

> 🚀 **在线作品展示**：<https://tty-10.github.io/permission-system/>
> 📖 **API 文档（Swagger）**：启动服务后访问 `http://localhost:8000/docs`

## ✨ 功能特性

- **认证授权** — JWT 双 Token（Access + Refresh）、PBKDF2-SHA256 密码哈希、OAuth2
- **用户管理** — 用户 CRUD、角色分配、启停用、密码修改
- **角色管理** — 角色 CRUD、权限分配、菜单分配
- **权限管理** — 细粒度权限码（如 `user:create`）、权限分组
- **菜单管理** — 动态菜单树、按角色过滤可见菜单
- **组织架构** — 多层级组织树（集团/公司/部门/岗位）
- **数据字典** — 字典类型与字典数据管理
- **审计日志** — 登录/操作日志记录与查询
- **审批工作流** — 部门变更申请与审批流程
- **仪表盘** — 数据统计、角色分布、最近日志

## 🛠 技术栈

| 层 | 技术 |
|---|---|
| 语言 | Python 3.10+ |
| 框架 | FastAPI、Uvicorn |
| ORM | SQLAlchemy 2.x |
| 校验 | Pydantic 2.x |
| 数据库 | SQLite（可切换 MySQL/PostgreSQL） |
| 认证 | python-jose (JWT)、PBKDF2-SHA256 |

## 🚀 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 初始化种子数据（创建 admin/user 账号、权限、菜单等）
python seed.py

# 3. 启动服务
uvicorn main:app --reload --port 8000

# 4. 打开 API 文档
# http://localhost:8000/docs
```

### 默认账号

| 用户名 | 密码 | 角色 |
|---|---|---|
| `admin` | `admin123` | 超级管理员 |
| `user` | `user123` | 运营人员 |

> ⚠️ 生产环境请立即修改默认密码，并将 `auth.py` 中的 `SECRET_KEY` 移入环境变量。

## 📁 项目结构

```
permission-system/
├── main.py            # 应用入口
├── auth.py            # JWT + 密码哈希
├── database.py        # SQLite 连接
├── dependencies.py    # 权限校验依赖
├── models.py          # 数据模型（9 张表 + 4 张关联表）
├── schemas.py         # Pydantic 模式
├── seed.py            # 种子数据
├── routers/           # API 接口层（10 个模块）
├── crud/              # 数据访问层
└── docs/              # GitHub Pages 作品展示页
```

## 🔌 API 概览（前缀 `/api/v1`）

| 模块 | 路径 | 说明 |
|---|---|---|
| 认证 | `/auth/*` | 登录、注册、刷新、登出、个人信息 |
| 用户 | `/users/*` | 用户 CRUD 与角色分配 |
| 角色 | `/roles/*` | 角色 CRUD 与权限分配 |
| 权限 | `/permissions/*` | 权限清单、分组、校验 |
| 菜单 | `/menus/*` | 菜单树、CRUD、角色分配 |
| 组织 | `/organizations/*` | 组织树、CRUD、成员 |
| 字典 | `/dictionaries/*` | 字典类型与数据 |
| 仪表盘 | `/dashboard/*` | 统计、角色分布、最近日志 |
| 工作流 | `/workflow/*` | 部门变更申请与审批 |
| 日志 | `/logs` | 审计日志查询 |

## 📜 许可证

[MIT](LICENSE)
