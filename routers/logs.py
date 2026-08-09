"""审计日志路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import AuditLogOut, ApiResponse
from crud.audit import get_audit_logs
from dependencies import get_current_active_user

router = APIRouter(prefix="/api/v1/logs", tags=["审计日志"])


@router.get("", response_model=ApiResponse)
def list_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    action: str = "",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """审计日志列表"""
    skip = (page - 1) * page_size
    logs, total = get_audit_logs(db, skip=skip, limit=page_size, action=action)
    data = [
        AuditLogOut(
            id=log.id, user_id=log.user_id, username=log.username,
            action=log.action, target_type=log.target_type,
            target_id=log.target_id, detail=log.detail,
            ip_address=log.ip_address, status=log.status,
            created_at=log.created_at,
        ).model_dump()
        for log in logs
    ]
    return ApiResponse(data=data, total=total)
