"""菜单路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, Role, Menu as MenuModel
from schemas import MenuCreate, MenuUpdate, ApiResponse
from crud.menus import (
    get_menu, get_menus,
    create_menu, update_menu, delete_menu, build_menu_tree,
)
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/menus", tags=["菜单管理"])


@router.get("/tree", response_model=ApiResponse)
def get_menu_tree(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """获取菜单树（按角色过滤）"""
    if current_user.is_superuser:
        menus = get_menus(db)
    else:
        # 非超管：获取用户角色关联的菜单
        role_ids = [r.id for r in current_user.roles]
        if not role_ids:
            return ApiResponse(data=[])
        # 去重
        seen = set()
        menus = []
        for role in current_user.roles:
            for menu in role.menus:
                if menu.id not in seen:
                    seen.add(menu.id)
                    menus.append(menu)
        menus.sort(key=lambda m: (m.sort_order, m.id))

    tree = build_menu_tree(menus)
    return ApiResponse(data=tree)


@router.get("/all", response_model=ApiResponse)
def get_all_menus(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """获取所有菜单（树形，用于管理）"""
    menus = get_menus(db)
    tree = build_menu_tree(menus)
    return ApiResponse(data=tree)


@router.post("", response_model=ApiResponse)
def add_menu(
    data: MenuCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建菜单"""
    menu = create_menu(db, **data.model_dump())
    return ApiResponse(message="创建成功", data={"id": menu.id})


@router.put("/{menu_id}", response_model=ApiResponse)
def edit_menu(
    menu_id: int,
    data: MenuUpdate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """编辑菜单"""
    menu = update_menu(db, menu_id, **data.model_dump(exclude_none=True))
    if not menu:
        raise HTTPException(status_code=404, detail="菜单不存在")
    return ApiResponse(message="更新成功")


@router.delete("/{menu_id}", response_model=ApiResponse)
def remove_menu(
    menu_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除菜单"""
    if not delete_menu(db, menu_id):
        raise HTTPException(status_code=404, detail="菜单不存在")
    return ApiResponse(message="删除成功")


@router.put("/{menu_id}/roles", response_model=ApiResponse)
def assign_menu_roles(
    menu_id: int,
    role_ids: list[int],
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """分配菜单可见角色"""
    menu = get_menu(db, menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="菜单不存在")
    roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
    menu.roles = roles
    db.commit()
    return ApiResponse(message="角色分配成功")
