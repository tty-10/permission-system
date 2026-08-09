"""权限 CRUD"""
from sqlalchemy.orm import Session
from models import Permission


def get_permissions(
    db: Session,
    skip: int = 0,
    limit: int = 200,
    group: str = "",
) -> tuple[list[Permission], int]:
    query = db.query(Permission)
    if group:
        query = query.filter(Permission.group == group)
    total = query.count()
    perms = query.order_by(Permission.group, Permission.id).offset(skip).limit(limit).all()
    return perms, total


def create_permission(
    db: Session, name: str, code: str,
    description: str = "", group: str = "",
) -> Permission:
    perm = Permission(name=name, code=code, description=description, group=group)
    db.add(perm)
    db.commit()
    db.refresh(perm)
    return perm


def get_permission_groups(db: Session) -> list[str]:
    """获取所有权限分组"""
    results = db.query(Permission.group).distinct().filter(
        Permission.group != ""
    ).order_by(Permission.group).all()
    return [r[0] for r in results]


def delete_permission(db: Session, perm_id: int) -> bool:
    perm = db.query(Permission).filter(Permission.id == perm_id).first()
    if not perm:
        return False
    db.delete(perm)
    db.commit()
    return True
