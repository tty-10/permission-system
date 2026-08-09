"""审批工作流路由"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import User, Organization
from schemas import (
    DeptChangeRequestCreate, DeptChangeRequestOut,
    DeptChangeApprove, ApiResponse,
)
from crud.workflow import (
    create_request, get_requests, get_request,
    approve_request, reject_request,
)
from dependencies import get_current_active_user

router = APIRouter(prefix="/api/v1/workflow", tags=["审批工作流"])


def _format_request(req) -> dict:
    """格式化申请输出"""
    return {
        "id": req.id,
        "applicant_id": req.applicant_id,
        "applicant_name": req.applicant.username if req.applicant else "",
        "current_dept_id": req.current_dept_id,
        "current_dept_name": req.current_dept.name if req.current_dept else "",
        "target_dept_id": req.target_dept_id,
        "target_dept_name": req.target_dept.name if req.target_dept else "",
        "reason": req.reason,
        "status": req.status,
        "approver_id": req.approver_id,
        "approver_name": req.approver.username if req.approver else "",
        "approved_at": req.approved_at.isoformat() if req.approved_at else None,
        "comment": req.comment,
        "created_at": req.created_at.isoformat() if req.created_at else None,
    }


@router.post("/requests", response_model=ApiResponse)
def submit_request(
    data: DeptChangeRequestCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """提交部门变更申请"""
    # 获取用户当前组织（第一个组织作为当前部门）
    current_org = current_user.organizations[0] if current_user.organizations else None
    if not current_org:
        raise HTTPException(status_code=400, detail="你尚未分配组织")

    target_org = db.query(Organization).filter(Organization.id == data.target_dept_id).first()
    if not target_org:
        raise HTTPException(status_code=404, detail="目标部门不存在")

    req = create_request(
        db,
        applicant_id=current_user.id,
        current_dept_id=current_org.id,
        target_dept_id=data.target_dept_id,
        reason=data.reason,
    )
    return ApiResponse(message="申请已提交", data=_format_request(req))


@router.get("/requests", response_model=ApiResponse)
def list_requests(
    status: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """申请列表"""
    skip = (page - 1) * page_size
    requests, total = get_requests(
        db, skip=skip, limit=page_size,
        status=status,
        applicant_id=current_user.id if not current_user.is_superuser else None,
    )
    data = [_format_request(r) for r in requests]
    return ApiResponse(data=data, total=total)


@router.get("/requests/pending", response_model=ApiResponse)
def list_pending_requests(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """待审批列表（超管可见全部）"""
    if current_user.is_superuser:
        requests, total = get_requests(db, status="pending")
    else:
        # 普通用户只看自己的
        requests, total = get_requests(
            db, status="pending", applicant_id=current_user.id
        )
    data = [_format_request(r) for r in requests]
    return ApiResponse(data=data, total=total)


@router.post("/requests/{req_id}/review", response_model=ApiResponse)
def review_request(
    req_id: int,
    data: DeptChangeApprove,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """审批申请（approve / reject）"""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="仅管理员可审批")

    req = get_request(db, req_id)
    if not req:
        raise HTTPException(status_code=404, detail="申请不存在")
    if req.status != "pending":
        raise HTTPException(status_code=400, detail="该申请已处理")

    if data.action == "approve":
        result = approve_request(db, req_id, current_user.id, data.comment)
        return ApiResponse(message="已通过", data=_format_request(result))
    else:
        result = reject_request(db, req_id, current_user.id, data.comment)
        return ApiResponse(message="已驳回", data=_format_request(result))
