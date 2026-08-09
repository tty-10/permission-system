"""角色 CRUD"""
from sqlalchemy.orm import Session
from models import Role, Permission


def get_role(db: Session, role_id: int) -> Role | None:
    return db.query(Role).filter(Role.id == role_id).first()


def get_role_by_code(db: Session, code: str) -> Role | None:
    return db.query(Role).filter(Role.code == code).first()


def get_roles(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[Role], int]:
    query = db.query(Role)
    total = query.count()
    roles = query.order_by(Role.id).offset(skip).limit(limit).all()
    return roles, total


def create_role(db: Session, name: str, code: str, description: str = "") -> Role:
    role = Role(name=name, code=code, description=description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def update_role(db: Session, role_id: int, **kwargs) -> Role | None:
    role = get_role(db, role_id)
    if not role:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(role, key):
            setattr(role, key, value)
    db.commit()
    db.refresh(role)
    return role


def delete_role(db: Session, role_id: int) -> bool:
    role = get_role(db, role_id)
    if not role:
        return False
    db.delete(role)
    db.commit()
    return True


def set_role_permissions(db: Session, role_id: int, perm_ids: list[int]) -> Role | None:
    role = get_role(db, role_id)
    if not role:
        return None
    perms = db.query(Permission).filter(Permission.id.in_(perm_ids)).all()
    role.permissions = perms
    db.commit()
    db.refresh(role)
    return role
