"""仪表盘统计"""
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from models import User, Role, Permission, Menu, Organization, DeptChangeRequest
from crud.audit import count_today_logins


def get_dashboard_stats(db: Session) -> dict:
    """获取仪表盘统计数据"""
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_roles = db.query(Role).count()
    total_permissions = db.query(Permission).count()
    total_menus = db.query(Menu).count()
    total_organizations = db.query(Organization).count()
    pending_approvals = db.query(DeptChangeRequest).filter(
        DeptChangeRequest.status == "pending"
    ).count()
    today_logins = count_today_logins(db)

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_roles": total_roles,
        "total_permissions": total_permissions,
        "total_menus": total_menus,
        "total_organizations": total_organizations,
        "pending_approvals": pending_approvals,
        "today_logins": today_logins,
    }


def get_role_distribution(db: Session) -> list[dict]:
    """获取角色分布数据"""
    from models import Role, user_roles
    results = (
        db.query(Role.name, Role.id)
        .all()
    )
    data = []
    for name, rid in results:
        count = db.execute(
            user_roles.select().where(user_roles.c.role_id == rid)
        ).fetchall()
        data.append({"name": name, "value": len(count)})
    return data


def get_recent_logs(db: Session, limit: int = 10) -> list:
    """获取最近操作日志"""
    from models import AuditLog
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "username": log.username,
            "action": log.action,
            "target_type": log.target_type,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]
