"""数据字典路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import (
    DictTypeCreate, DictTypeOut, DictDataCreate, DictDataOut,
    ApiResponse,
)
from crud.dictionaries import (
    get_dict_types, get_dict_type, get_dict_type_by_code,
    create_dict_type, update_dict_type, delete_dict_type,
    get_dict_data, create_dict_data, update_dict_data, delete_dict_data,
)
from dependencies import get_current_active_user, require_superuser

router = APIRouter(prefix="/api/v1/dictionaries", tags=["数据字典"])


# ---------- 字典类型 ----------

@router.get("/types", response_model=ApiResponse)
def list_dict_types(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """字典类型列表"""
    skip = (page - 1) * page_size
    types, total = get_dict_types(db, skip=skip, limit=page_size)
    data = [DictTypeOut(id=t.id, name=t.name, code=t.code,
                        remark=t.remark, is_active=t.is_active).model_dump()
            for t in types]
    return ApiResponse(data=data, total=total)


@router.post("/types", response_model=ApiResponse)
def add_dict_type(
    data: DictTypeCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """创建字典类型"""
    if get_dict_type_by_code(db, data.code):
        raise HTTPException(status_code=400, detail="字典编码已存在")
    dt = create_dict_type(db, name=data.name, code=data.code, remark=data.remark)
    return ApiResponse(message="创建成功", data={"id": dt.id})


@router.put("/types/{type_id}", response_model=ApiResponse)
def edit_dict_type(
    type_id: int,
    data: DictTypeCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """编辑字典类型"""
    dt = update_dict_type(db, type_id, **data.model_dump())
    if not dt:
        raise HTTPException(status_code=404, detail="字典类型不存在")
    return ApiResponse(message="更新成功")


@router.delete("/types/{type_id}", response_model=ApiResponse)
def remove_dict_type(
    type_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除字典类型"""
    if not delete_dict_type(db, type_id):
        raise HTTPException(status_code=404, detail="字典类型不存在")
    return ApiResponse(message="删除成功")


# ---------- 字典数据 ----------

@router.get("/{type_code}/data", response_model=ApiResponse)
def list_dict_data(
    type_code: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """获取指定字典类型的数据列表"""
    data = get_dict_data(db, type_code)
    items = [
        DictDataOut(
            id=d.id, dict_type_id=d.dict_type_id,
            label=d.label, value=d.value, css_class=d.css_class,
            is_default=d.is_default, sort_order=d.sort_order,
            is_active=d.is_active, remark=d.remark,
        ).model_dump()
        for d in data
    ]
    return ApiResponse(data=items)


@router.post("/{type_id}/data", response_model=ApiResponse)
def add_dict_data(
    type_id: int,
    data: DictDataCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """添加字典数据项"""
    dt = get_dict_type(db, type_id)
    if not dt:
        raise HTTPException(status_code=404, detail="字典类型不存在")
    dd = create_dict_data(db, dict_type_id=type_id, label=data.label,
                          value=data.value, css_class=data.css_class,
                          is_default=data.is_default, sort_order=data.sort_order,
                          remark=data.remark)
    return ApiResponse(message="创建成功", data={"id": dd.id})


@router.put("/data/{data_id}", response_model=ApiResponse)
def edit_dict_data(
    data_id: int,
    data: DictDataCreate,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """编辑字典数据项"""
    dd = update_dict_data(db, data_id, **data.model_dump())
    if not dd:
        raise HTTPException(status_code=404, detail="字典数据不存在")
    return ApiResponse(message="更新成功")


@router.delete("/data/{data_id}", response_model=ApiResponse)
def remove_dict_data(
    data_id: int,
    _: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    """删除字典数据项"""
    if not delete_dict_data(db, data_id):
        raise HTTPException(status_code=404, detail="字典数据不存在")
    return ApiResponse(message="删除成功")
