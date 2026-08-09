"""用户 CRUD"""
from sqlalchemy.orm import Session
from models import User, Role
from auth import get_password_hash, verify_password


def get_user(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def get_users(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    keyword: str = "",
) -> tuple[list[User], int]:
    query = db.query(User)
    if keyword:
        query = query.filter(
            User.username.contains(keyword) |
            User.real_name.contains(keyword) |
            User.phone.contains(keyword)
        )
    total = query.count()
    users = query.order_by(User.id).offset(skip).limit(limit).all()
    return users, total


def create_user(db: Session, username: str, password: str, **kwargs) -> User:
    user = User(
        username=username,
        password_hash=get_password_hash(password),
        **kwargs
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user_id: int, **kwargs) -> User | None:
    user = get_user(db, user_id)
    if not user:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(user, key):
            setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    user = get_user(db, user_id)
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True


def change_password(db: Session, user_id: int, old_pwd: str, new_pwd: str) -> bool:
    user = get_user(db, user_id)
    if not user or not verify_password(old_pwd, user.password_hash):
        return False
    user.password_hash = get_password_hash(new_pwd)
    db.commit()
    return True


def set_user_roles(db: Session, user_id: int, role_ids: list[int]) -> User | None:
    user = get_user(db, user_id)
    if not user:
        return None
    roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
    user.roles = roles
    db.commit()
    db.refresh(user)
    return user
