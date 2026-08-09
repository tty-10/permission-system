"""审计日志 CRUD"""
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from models import AuditLog


def log_action(
    db: Session,
    user_id: int | None,
    username: str,
    action: str,
    target_type: str = "",
    target_id: int | None = None,
    detail: str = "",
    ip_address: str = "",
    status: str = "success",
) -> AuditLog:
    """记录审计日志"""
    log = AuditLog(
        user_id=user_id,
        username=username,
        action=action,
        target_type=target_type,
        target_id=target_id,
        detail=detail,
        ip_address=ip_address,
        status=status,
    )
    db.add(log)
    db.commit()
    return log


def get_audit_logs(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    user_id: int | None = None,
    action: str | None = None,
) -> tuple[list[AuditLog], int]:
    """获取审计日志列表"""
    query = db.query(AuditLog)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    if action:
        query = query.filter(AuditLog.action == action)
    total = query.count()
    logs = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
    return logs, total


def count_today_logins(db: Session) -> int:
    """统计今日登录次数"""
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return db.query(AuditLog).filter(
        AuditLog.action == "login",
        AuditLog.status == "success",
        AuditLog.created_at >= today_start,
    ).count()
