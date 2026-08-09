"""仪表盘路由"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import ApiResponse
from crud.dashboard import get_dashboard_stats, get_role_distribution, get_recent_logs
from dependencies import get_current_active_user

router = APIRouter(prefix="/api/v1/dashboard", tags=["仪表盘"])


@router.get("/stats", response_model=ApiResponse)
def dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """仪表盘统计数据"""
    stats = get_dashboard_stats(db)
    return ApiResponse(data=stats)


@router.get("/role-distribution", response_model=ApiResponse)
def role_distribution(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """角色分布"""
    data = get_role_distribution(db)
    return ApiResponse(data=data)


@router.get("/recent-logs", response_model=ApiResponse)
def recent_logs(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """最近操作日志"""
    data = get_recent_logs(db)
    return ApiResponse(data=data)
