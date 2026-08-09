"""用户管理路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import (
    UserCreate, UserUpdate, UserOut, ApiResponse, UserRolesUpdate,
)
from crud.users import (
    get_user, get_user_by_username, get_users,
    create_user, update_user, delete_user, set_user_roles,
)
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/users", tags=["用户管理"])


@router.get("", response_model=ApiResponse)
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = "",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """用户列表（分页）"""
    skip = (page - 1) * page_size
    users, total = get_users(db, skip=skip, limit=page_size, keyword=keyword)
    data = [
        UserOut(
            id=u.id, username=u.username, real_name=u.real_name,
            phone=u.phone, email=u.email, avatar=u.avatar,
            gender=u.gender, is_active=u.is_active, is_superuser=u.is_superuser,
            role_names=u.role_names, permission_codes=[],
            created_at=u.created_at,
        ).model_dump()
        for u in users
    ]
    return ApiResponse(data=data, total=total)


@router.get("/{user_id}", response_model=ApiResponse)
def get_user_detail(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """用户详情"""
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return ApiResponse(data=UserOut(
        id=user.id, username=user.username, real_name=user.real_name,
        phone=user.phone, email=user.email, avatar=user.avatar,
        gender=user.gender, is_active=user.is_active, is_superuser=user.is_superuser,
        role_names=user.role_names,
        permission_codes=user.permission_codes,
        created_at=user.created_at,
    ).model_dump())


@router.post("", response_model=ApiResponse)
def add_user(
    data: UserCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建用户（需超级管理员）"""
    if get_user_by_username(db, data.username):
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = create_user(db, username=data.username, password=data.password,
                       real_name=data.real_name, phone=data.phone, email=data.email)
    return ApiResponse(message="创建成功", data={"id": user.id})


@router.put("/{user_id}", response_model=ApiResponse)
def edit_user(
    user_id: int,
    data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """编辑用户"""
    user = update_user(db, user_id, **data.model_dump(exclude_none=True))
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return ApiResponse(message="更新成功")


@router.delete("/{user_id}", response_model=ApiResponse)
def remove_user(
    user_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除用户（需超级管理员）"""
    if not delete_user(db, user_id):
        raise HTTPException(status_code=404, detail="用户不存在")
    return ApiResponse(message="删除成功")


@router.put("/{user_id}/roles", response_model=ApiResponse)
def assign_roles(
    user_id: int,
    data: UserRolesUpdate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """分配用户角色"""
    user = set_user_roles(db, user_id, data.role_ids)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return ApiResponse(message="角色分配成功", data={"role_ids": data.role_ids})
