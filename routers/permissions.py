"""权限路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import PermissionCreate, PermissionOut, ApiResponse
from crud.permissions import (
    get_permissions, create_permission,
    get_permission_groups, delete_permission,
)
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/permissions", tags=["权限管理"])


@router.get("", response_model=ApiResponse)
def list_permissions(
    group: str = "",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """权限列表（按分组筛选）"""
    perms, total = get_permissions(db, group=group)
    data = [
        PermissionOut(
            id=p.id, name=p.name, code=p.code,
            description=p.description, group=p.group, is_active=p.is_active,
        ).model_dump()
        for p in perms
    ]
    return ApiResponse(data=data, total=total)


@router.get("/groups", response_model=ApiResponse)
def list_groups(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """权限分组列表"""
    groups = get_permission_groups(db)
    return ApiResponse(data=groups)


@router.post("", response_model=ApiResponse)
def add_permission(
    data: PermissionCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建权限"""
    perm = create_permission(db, name=data.name, code=data.code,
                              description=data.description, group=data.group)
    return ApiResponse(message="创建成功", data={"id": perm.id})


@router.delete("/{perm_id}", response_model=ApiResponse)
def remove_permission(
    perm_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除权限"""
    if not delete_permission(db, perm_id):
        raise HTTPException(status_code=404, detail="权限不存在")
    return ApiResponse(message="删除成功")


@router.get("/check", response_model=ApiResponse)
def check_permission(
    code: str,
    current_user: User = Depends(get_current_active_user),
):
    """校验当前用户是否有某权限（供前端 v-permission 调用）"""
    has_perm = current_user.is_superuser or code in current_user.permission_codes
    return ApiResponse(data={"code": code, "has_permission": has_perm})
