"""角色管理路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import User, Role
from schemas import (
    RoleCreate, RoleUpdate, RoleOut, ApiResponse,
    RolePermissionsUpdate,
)
from crud.roles import (
    get_role, get_role_by_code, get_roles,
    create_role, update_role, delete_role, set_role_permissions,
)
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/roles", tags=["角色管理"])


@router.get("", response_model=ApiResponse)
def list_roles(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """角色列表"""
    skip = (page - 1) * page_size
    roles, total = get_roles(db, skip=skip, limit=page_size)
    data = [
        RoleOut(
            id=r.id, name=r.name, code=r.code,
            description=r.description, is_active=r.is_active,
            created_at=r.created_at,
            permission_codes=[p.code for p in r.permissions],
            user_count=len(r.users),
        ).model_dump()
        for r in roles
    ]
    return ApiResponse(data=data, total=total)


@router.get("/{role_id}", response_model=ApiResponse)
def get_role_detail(
    role_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """角色详情"""
    role = get_role(db, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return ApiResponse(data=RoleOut(
        id=role.id, name=role.name, code=role.code,
        description=role.description, is_active=role.is_active,
        created_at=role.created_at,
        permission_codes=[p.code for p in role.permissions],
        user_count=len(role.users),
    ).model_dump())


@router.post("", response_model=ApiResponse)
def add_role(
    data: RoleCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建角色"""
    if get_role_by_code(db, data.code):
        raise HTTPException(status_code=400, detail="角色编码已存在")
    role = create_role(db, name=data.name, code=data.code, description=data.description)
    return ApiResponse(message="创建成功", data={"id": role.id})


@router.put("/{role_id}", response_model=ApiResponse)
def edit_role(
    role_id: int,
    data: RoleUpdate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """编辑角色"""
    role = update_role(db, role_id, **data.model_dump(exclude_none=True))
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return ApiResponse(message="更新成功")


@router.delete("/{role_id}", response_model=ApiResponse)
def remove_role(
    role_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除角色"""
    if not delete_role(db, role_id):
        raise HTTPException(status_code=404, detail="角色不存在")
    return ApiResponse(message="删除成功")


@router.put("/{role_id}/permissions", response_model=ApiResponse)
def assign_permissions(
    role_id: int,
    data: RolePermissionsUpdate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """分配角色权限"""
    role = set_role_permissions(db, role_id, data.permission_ids)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return ApiResponse(message="权限分配成功")
