"""审批工作流 CRUD"""
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from models import DeptChangeRequest, User, Organization


def create_request(
    db: Session,
    applicant_id: int,
    current_dept_id: int,
    target_dept_id: int,
    reason: str = "",
) -> DeptChangeRequest:
    req = DeptChangeRequest(
        applicant_id=applicant_id,
        current_dept_id=current_dept_id,
        target_dept_id=target_dept_id,
        reason=reason,
        status="pending",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


def get_requests(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    status: str = "",
    applicant_id: int | None = None,
) -> tuple[list[DeptChangeRequest], int]:
    query = db.query(DeptChangeRequest)
    if status:
        query = query.filter(DeptChangeRequest.status == status)
    if applicant_id is not None:
        query = query.filter(DeptChangeRequest.applicant_id == applicant_id)
    total = query.count()
    requests = query.order_by(DeptChangeRequest.created_at.desc()).offset(skip).limit(limit).all()
    return requests, total


def get_request(db: Session, req_id: int) -> DeptChangeRequest | None:
    return db.query(DeptChangeRequest).filter(DeptChangeRequest.id == req_id).first()


def approve_request(
    db: Session,
    req_id: int,
    approver_id: int,
    comment: str = "",
) -> DeptChangeRequest | None:
    req = get_request(db, req_id)
    if not req or req.status != "pending":
        return None
    req.status = "approved"
    req.approver_id = approver_id
    req.approved_at = datetime.now(timezone.utc)
    req.comment = comment
    db.commit()
    db.refresh(req)
    return req


def reject_request(
    db: Session,
    req_id: int,
    approver_id: int,
    comment: str = "",
) -> DeptChangeRequest | None:
    req = get_request(db, req_id)
    if not req or req.status != "pending":
        return None
    req.status = "rejected"
    req.approver_id = approver_id
    req.approved_at = datetime.now(timezone.utc)
    req.comment = comment
    db.commit()
    db.refresh(req)
    return req
