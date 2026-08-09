"""数据字典 CRUD"""
from sqlalchemy.orm import Session
from models import DictType, DictData


# ---------- 字典类型 ----------

def get_dict_types(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[DictType], int]:
    query = db.query(DictType)
    total = query.count()
    types = query.order_by(DictType.id).offset(skip).limit(limit).all()
    return types, total


def get_dict_type(db: Session, type_id: int) -> DictType | None:
    return db.query(DictType).filter(DictType.id == type_id).first()


def get_dict_type_by_code(db: Session, code: str) -> DictType | None:
    return db.query(DictType).filter(DictType.code == code).first()


def create_dict_type(db: Session, name: str, code: str, remark: str = "") -> DictType:
    dt = DictType(name=name, code=code, remark=remark)
    db.add(dt)
    db.commit()
    db.refresh(dt)
    return dt


def update_dict_type(db: Session, type_id: int, **kwargs) -> DictType | None:
    dt = get_dict_type(db, type_id)
    if not dt:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(dt, key):
            setattr(dt, key, value)
    db.commit()
    db.refresh(dt)
    return dt


def delete_dict_type(db: Session, type_id: int) -> bool:
    dt = get_dict_type(db, type_id)
    if not dt:
        return False
    db.delete(dt)  # cascade 会删除关联的 DictData
    db.commit()
    return True


# ---------- 字典数据 ----------

def get_dict_data(db: Session, type_code: str) -> list[DictData]:
    """根据字典编码获取所有字典数据"""
    dt = get_dict_type_by_code(db, type_code)
    if not dt:
        return []
    return db.query(DictData).filter(
        DictData.dict_type_id == dt.id,
        DictData.is_active == True
    ).order_by(DictData.sort_order).all()


def create_dict_data(
    db: Session, dict_type_id: int,
    label: str, value: str, **kwargs
) -> DictData:
    dd = DictData(dict_type_id=dict_type_id, label=label, value=value, **kwargs)
    db.add(dd)
    db.commit()
    db.refresh(dd)
    return dd


def update_dict_data(db: Session, data_id: int, **kwargs) -> DictData | None:
    dd = db.query(DictData).filter(DictData.id == data_id).first()
    if not dd:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(dd, key):
            setattr(dd, key, value)
    db.commit()
    db.refresh(dd)
    return dd


def delete_dict_data(db: Session, data_id: int) -> bool:
    dd = db.query(DictData).filter(DictData.id == data_id).first()
    if not dd:
        return False
    db.delete(dd)
    db.commit()
    return True
