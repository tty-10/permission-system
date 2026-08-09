"""组织架构路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, Organization as OrgModel
from schemas import (
    OrganizationCreate, OrganizationUpdate, ApiResponse,
)
from crud.organizations import (
    get_organization, get_organizations,
    create_organization, update_organization,
    delete_organization, build_org_tree,
)
from crud.users import get_user
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/organizations", tags=["组织架构"])


@router.get("/tree", response_model=ApiResponse)
def get_org_tree(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """组织架构树"""
    orgs = get_organizations(db)
    tree = build_org_tree(orgs)
    return ApiResponse(data=tree)


@router.post("", response_model=ApiResponse)
def add_organization(
    data: OrganizationCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建组织节点"""
    org = create_organization(db, **data.model_dump())
    return ApiResponse(message="创建成功", data={"id": org.id})


@router.put("/{org_id}", response_model=ApiResponse)
def edit_organization(
    org_id: int,
    data: OrganizationUpdate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """编辑组织"""
    org = update_organization(db, org_id, **data.model_dump(exclude_none=True))
    if not org:
        raise HTTPException(status_code=404, detail="组织不存在")
    return ApiResponse(message="更新成功")


@router.delete("/{org_id}", response_model=ApiResponse)
def remove_organization(
    org_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除组织"""
    if not delete_organization(db, org_id):
        raise HTTPException(status_code=404, detail="组织不存在")
    return ApiResponse(message="删除成功")


@router.get("/{org_id}/members", response_model=ApiResponse)
def get_org_members(
    org_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """获取组织成员"""
    org = get_organization(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="组织不存在")
    members = [
        {
            "id": u.id, "username": u.username,
            "real_name": u.real_name, "phone": u.phone,
        }
        for u in org.users
    ]
    return ApiResponse(data=members)
