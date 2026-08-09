"""Pydantic 模式定义"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ---------- 统一响应 ----------

class ApiResponse(BaseModel):
    """统一 API 响应格式"""
    code: int = 200
    message: str = "操作成功"
    data: Optional[dict | list] = None
    total: Optional[int] = None


# ---------- 用户 ----------

class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    real_name: str = ""
    phone: str = ""
    email: str = ""


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    is_active: Optional[bool] = None


class UserOut(BaseModel):
    id: int
    username: str
    real_name: str
    phone: str
    email: str
    avatar: str
    gender: str
    is_active: bool
    is_superuser: bool
    role_names: List[str] = []
    permission_codes: List[str] = []
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChangePassword(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)


# ---------- 认证 ----------

class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginForm(BaseModel):
    username: str
    password: str


class RefreshForm(BaseModel):
    refresh_token: str


# ---------- 角色 ----------

class RoleCreate(BaseModel):
    name: str = Field(..., max_length=50)
    code: str = Field(..., max_length=50)
    description: str = ""


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class RoleOut(BaseModel):
    id: int
    name: str
    code: str
    description: str
    is_active: bool
    created_at: Optional[datetime] = None
    permission_codes: List[str] = []
    user_count: int = 0

    class Config:
        from_attributes = True


class RolePermissionsUpdate(BaseModel):
    permission_ids: List[int]


class UserRolesUpdate(BaseModel):
    role_ids: List[int]


# ---------- 权限 ----------

class PermissionCreate(BaseModel):
    name: str = Field(..., max_length=50)
    code: str = Field(..., max_length=100)
    description: str = ""
    group: str = ""


class PermissionOut(BaseModel):
    id: int
    name: str
    code: str
    description: str
    group: str
    is_active: bool

    class Config:
        from_attributes = True


# ---------- 菜单 ----------

class MenuCreate(BaseModel):
    name: str = Field(..., max_length=50)
    icon: str = ""
    path: str = ""
    component: str = ""
    permission_code: str = ""
    menu_type: str = "menu"
    sort_order: int = 0
    parent_id: Optional[int] = None


class MenuUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    path: Optional[str] = None
    component: Optional[str] = None
    permission_code: Optional[str] = None
    menu_type: Optional[str] = None
    sort_order: Optional[int] = None
    parent_id: Optional[int] = None
    is_active: Optional[bool] = None


class MenuOut(BaseModel):
    id: int
    name: str
    icon: str
    path: str
    component: str
    permission_code: str
    menu_type: str
    sort_order: int
    is_active: bool
    parent_id: Optional[int] = None
    children: List["MenuOut"] = []

    class Config:
        from_attributes = True


# ---------- 组织架构 ----------

class OrganizationCreate(BaseModel):
    name: str = Field(..., max_length=100)
    org_type: str = Field(..., pattern="^(group|company|dept|position)$")
    code: str = Field(..., max_length=50)
    leader_name: str = ""
    phone: str = ""
    sort_order: int = 0
    parent_id: Optional[int] = None


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    org_type: Optional[str] = None
    leader_name: Optional[str] = None
    phone: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class OrganizationOut(BaseModel):
    id: int
    name: str
    org_type: str
    code: str
    leader_name: str
    phone: str
    sort_order: int
    is_active: bool
    parent_id: Optional[int] = None
    children: List["OrganizationOut"] = []

    class Config:
        from_attributes = True


# ---------- 数据字典 ----------

class DictTypeCreate(BaseModel):
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    remark: str = ""


class DictTypeOut(BaseModel):
    id: int
    name: str
    code: str
    remark: str
    is_active: bool

    class Config:
        from_attributes = True


class DictDataCreate(BaseModel):
    label: str = Field(..., max_length=100)
    value: str = Field(..., max_length=100)
    css_class: str = ""
    is_default: bool = False
    sort_order: int = 0
    remark: str = ""


class DictDataOut(BaseModel):
    id: int
    dict_type_id: int
    label: str
    value: str
    css_class: str
    is_default: bool
    sort_order: int
    is_active: bool
    remark: str

    class Config:
        from_attributes = True


# ---------- 审计日志 ----------

class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    username: str
    action: str
    target_type: str
    target_id: Optional[int] = None
    detail: str
    ip_address: str
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- 部门变更申请 ----------

class DeptChangeRequestCreate(BaseModel):
    target_dept_id: int
    reason: str = ""


class DeptChangeRequestOut(BaseModel):
    id: int
    applicant_id: int
    applicant_name: str = ""
    current_dept_id: Optional[int] = None
    current_dept_name: str = ""
    target_dept_id: Optional[int] = None
    target_dept_name: str = ""
    reason: str
    status: str
    approver_id: Optional[int] = None
    approver_name: str = ""
    approved_at: Optional[datetime] = None
    comment: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DeptChangeApprove(BaseModel):
    action: str = Field(..., pattern="^(approve|reject)$")
    comment: str = ""


# ---------- 仪表盘 ----------

class DashboardStats(BaseModel):
    total_users: int = 0
    active_users: int = 0
    total_roles: int = 0
    total_permissions: int = 0
    total_menus: int = 0
    total_organizations: int = 0
    pending_approvals: int = 0
    today_logins: int = 0
