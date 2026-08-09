"""数据模型：用户、角色、权限、菜单、组织、字典、审批"""
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Text,
    ForeignKey, Table, JSON
)
from sqlalchemy.orm import relationship
from database import Base

# ---------- 关联表 ----------

user_roles = Table(
    "user_roles", Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)

role_permissions = Table(
    "role_permissions", Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)

role_menus = Table(
    "role_menus", Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("menu_id", Integer, ForeignKey("menus.id", ondelete="CASCADE"), primary_key=True),
)

user_organizations = Table(
    "user_organizations", Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("organization_id", Integer, ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
)


# ---------- 用户 ----------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    real_name = Column(String(50), default="", comment="真实姓名")
    phone = Column(String(20), default="", comment="手机号")
    email = Column(String(100), default="", comment="邮箱")
    avatar = Column(String(255), default="", comment="头像URL")
    gender = Column(String(10), default="unknown", comment="性别: male/female/unknown")
    is_active = Column(Boolean, default=True, comment="是否启用")
    is_superuser = Column(Boolean, default=False, comment="超级管理员")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # 关系
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    organizations = relationship("Organization", secondary=user_organizations, back_populates="users")

    @property
    def permission_codes(self) -> list:
        """获取用户所有权限标识符（含角色继承）"""
        if self.is_superuser:
            return ["*"]  # 超级管理员拥有所有权限
        codes = set()
        for role in self.roles:
            for perm in role.permissions:
                codes.add(perm.code)
        return sorted(codes)

    @property
    def role_names(self) -> list:
        return [role.name for role in self.roles]


# ---------- 角色 ----------

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, comment="角色名称")
    code = Column(String(50), unique=True, nullable=False, comment="角色编码")
    description = Column(String(200), default="", comment="角色描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    users = relationship("User", secondary=user_roles, back_populates="roles")
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")
    menus = relationship("Menu", secondary=role_menus, back_populates="roles")


# ---------- 权限 ----------

class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, comment="权限名称")
    code = Column(String(100), unique=True, nullable=False, comment="权限标识符, 如 user:add")
    description = Column(String(200), default="", comment="权限描述")
    group = Column(String(50), default="", comment="权限分组, 如 user/role/system")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")


# ---------- 菜单 ----------

class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, comment="菜单名称")
    icon = Column(String(50), default="", comment="图标")
    path = Column(String(200), default="", comment="路由路径")
    component = Column(String(200), default="", comment="组件路径")
    permission_code = Column(String(100), default="", comment="权限标识")
    menu_type = Column(String(20), default="menu", comment="类型: menu/directory/button")
    sort_order = Column(Integer, default=0, comment="排序号")
    is_active = Column(Boolean, default=True)
    parent_id = Column(Integer, ForeignKey("menus.id"), nullable=True, comment="父菜单ID")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    parent = relationship("Menu", remote_side=[id], backref="children")
    roles = relationship("Role", secondary=role_menus, back_populates="menus")


# ---------- 组织架构 ----------

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="组织名称")
    org_type = Column(String(20), nullable=False, comment="类型: group/company/dept/position")
    code = Column(String(50), unique=True, nullable=False, comment="组织编码")
    leader_name = Column(String(50), default="", comment="负责人")
    phone = Column(String(20), default="", comment="联系电话")
    sort_order = Column(Integer, default=0, comment="排序号")
    is_active = Column(Boolean, default=True)
    parent_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, comment="上级组织ID")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    parent = relationship("Organization", remote_side=[id], backref="children")
    users = relationship("User", secondary=user_organizations, back_populates="organizations")


# ---------- 数据字典 ----------

class DictType(Base):
    __tablename__ = "dict_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="字典名称")
    code = Column(String(50), unique=True, nullable=False, comment="字典编码")
    remark = Column(String(200), default="", comment="备注")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    items = relationship("DictData", back_populates="dict_type", cascade="all, delete-orphan")


class DictData(Base):
    __tablename__ = "dict_data"

    id = Column(Integer, primary_key=True, index=True)
    dict_type_id = Column(Integer, ForeignKey("dict_types.id", ondelete="CASCADE"), nullable=False)
    label = Column(String(100), nullable=False, comment="标签")
    value = Column(String(100), nullable=False, comment="值")
    css_class = Column(String(50), default="", comment="样式")
    is_default = Column(Boolean, default=False, comment="是否默认")
    sort_order = Column(Integer, default=0, comment="排序")
    is_active = Column(Boolean, default=True)
    remark = Column(String(200), default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关系
    dict_type = relationship("DictType", back_populates="items")


# ---------- 审计日志 ----------

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    username = Column(String(50), default="", comment="操作人")
    action = Column(String(50), nullable=False, comment="操作类型: login/logout/create/update/delete")
    target_type = Column(String(50), default="", comment="操作对象类型")
    target_id = Column(Integer, nullable=True, comment="操作对象ID")
    detail = Column(Text, default="", comment="操作详情")
    ip_address = Column(String(50), default="", comment="IP地址")
    status = Column(String(20), default="success", comment="状态: success/failure")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# ---------- 部门变更申请 ----------

class DeptChangeRequest(Base):
    __tablename__ = "dept_change_requests"

    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    current_dept_id = Column(Integer, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    target_dept_id = Column(Integer, ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    reason = Column(Text, default="", comment="申请原因")
    status = Column(String(20), default="pending", comment="状态: pending/approved/rejected")
    approver_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    comment = Column(Text, default="", comment="审批意见")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # 关系
    applicant = relationship("User", foreign_keys=[applicant_id])
    approver = relationship("User", foreign_keys=[approver_id])
    current_dept = relationship("Organization", foreign_keys=[current_dept_id])
    target_dept = relationship("Organization", foreign_keys=[target_dept_id])
