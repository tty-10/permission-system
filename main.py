"""FastAPI 入口 - 权限管理系统"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from database import engine, Base

# 创建所有数据库表
Base.metadata.create_all(bind=engine)

# 导入路由
from routers import (
    auth, users, roles, permissions, menus,
    organizations, dictionaries, dashboard, workflow, logs,
)

app = FastAPI(
    title="权限管理系统 API",
    description="基于 FastAPI + SQLite 的 RBAC 权限管理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    swagger_ui_parameters={
        "locale": "zh-CN",
        "docExpansion": "list",
        "defaultModelsExpandDepth": -1,
        "tagsSorter": "alpha",
        "operationsSorter": "method",
    },
    contact={"name": "权限系统开发组"},
    license_info={"name": "MIT"},
    openapi_tags=[
        {"name": "认证", "description": "用户登录、注册、Token 管理"},
        {"name": "用户管理", "description": "用户 CRUD 操作与角色分配"},
        {"name": "角色管理", "description": "角色 CRUD 操作与权限分配"},
        {"name": "权限管理", "description": "权限标识符管理与校验"},
        {"name": "菜单管理", "description": "动态菜单树与角色菜单分配"},
        {"name": "组织架构", "description": "多层级组织树管理"},
        {"name": "数据字典", "description": "字典类型与字典数据管理"},
        {"name": "仪表盘", "description": "系统数据统计与图表"},
        {"name": "审批工作流", "description": "部门变更申请与审批流程"},
        {"name": "审计日志", "description": "操作日志查询"},
    ],
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": f"服务器内部错误: {str(exc)}",
            "data": None,
        },
    )


# 注册路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(roles.router)
app.include_router(permissions.router)
app.include_router(menus.router)
app.include_router(organizations.router)
app.include_router(dictionaries.router)
app.include_router(dashboard.router)
app.include_router(workflow.router)
app.include_router(logs.router)


@app.get("/")
async def root():
    return {
        "name": "权限管理系统 API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
