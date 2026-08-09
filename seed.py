"""种子数据脚本 — 创建初始数据"""
from database import SessionLocal, engine, Base
from models import User, Role, Permission, Menu, Organization, DictType, DictData
from auth import get_password_hash

# 创建表
Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()

    try:
        # 检查是否已有数据
        if db.query(User).count() > 0:
            print("数据库已有数据，跳过种子创建")
            return

        # ========== 1. 创建超级管理员 ==========
        admin = User(
            username="admin",
            password_hash=get_password_hash("admin123"),
            real_name="系统管理员",
            phone="13800000000",
            email="admin@example.com",
            is_active=True,
            is_superuser=True,
        )
        db.add(admin)

        user = User(
            username="user",
            password_hash=get_password_hash("user123"),
            real_name="普通用户",
            phone="13800000001",
            email="user@example.com",
            is_active=True,
            is_superuser=False,
        )
        db.add(user)
        db.flush()

        # ========== 2. 创建权限 ==========
        permissions_data = [
            # 用户管理
            ("用户查询", "user:list", "查看用户列表", "用户管理"),
            ("用户创建", "user:create", "创建新用户", "用户管理"),
            ("用户编辑", "user:update", "编辑用户信息", "用户管理"),
            ("用户删除", "user:delete", "删除用户", "用户管理"),
            ("用户角色分配", "user:assign_role", "为用户分配角色", "用户管理"),
            # 角色管理
            ("角色查询", "role:list", "查看角色列表", "角色管理"),
            ("角色创建", "role:create", "创建新角色", "角色管理"),
            ("角色编辑", "role:update", "编辑角色信息", "角色管理"),
            ("角色删除", "role:delete", "删除角色", "角色管理"),
            ("角色权限分配", "role:assign_perm", "为角色分配权限", "角色管理"),
            # 菜单管理
            ("菜单查询", "menu:list", "查看菜单", "菜单管理"),
            ("菜单创建", "menu:create", "创建菜单", "菜单管理"),
            ("菜单编辑", "menu:update", "编辑菜单", "菜单管理"),
            ("菜单删除", "menu:delete", "删除菜单", "菜单管理"),
            # 组织管理
            ("组织查询", "org:list", "查看组织架构", "组织管理"),
            ("组织创建", "org:create", "创建组织节点", "组织管理"),
            ("组织编辑", "org:update", "编辑组织", "组织管理"),
            ("组织删除", "org:delete", "删除组织", "组织管理"),
            # 字典管理
            ("字典查询", "dict:list", "查看数据字典", "字典管理"),
            ("字典创建", "dict:create", "创建字典", "字典管理"),
            ("字典编辑", "dict:update", "编辑字典", "字典管理"),
            ("字典删除", "dict:delete", "删除字典", "字典管理"),
            # 系统配置
            ("系统配置查看", "system:config", "查看系统配置", "系统管理"),
            ("系统配置编辑", "system:edit", "编辑系统配置", "系统管理"),
            # 仪表盘
            ("仪表盘查看", "dashboard:view", "查看仪表盘", "仪表盘"),
            # 审计日志
            ("日志查看", "log:list", "查看审计日志", "系统管理"),
            # 审批流程
            ("部门变更申请", "workflow:apply", "提交部门变更申请", "审批管理"),
            ("审批处理", "workflow:review", "处理审批请求", "审批管理"),
        ]

        perm_objects = []
        for name, code, desc, group in permissions_data:
            perm = Permission(name=name, code=code, description=desc, group=group)
            db.add(perm)
            perm_objects.append(perm)
        db.flush()

        # ========== 3. 创建角色 ==========
        admin_role = Role(name="超级管理员", code="super_admin", description="拥有所有权限")
        db.add(admin_role)

        ops_role = Role(name="运营人员", code="operator", description="日常运营管理")
        db.add(ops_role)

        view_role = Role(name="访客", code="guest", description="仅查看权限")
        db.add(view_role)
        db.flush()

        # 超管角色分配所有权限
        admin_role.permissions = perm_objects

        # 运营角色分配部分权限
        ops_perms = [p for p in perm_objects if p.code in [
            "user:list", "role:list", "menu:list", "org:list",
            "dict:list", "dashboard:view", "log:list",
            "workflow:apply",
        ]]
        ops_role.permissions = ops_perms

        # 访客角色分配查看权限
        view_perms = [p for p in perm_objects if p.code in [
            "user:list", "role:list", "menu:list", "org:list",
            "dict:list", "dashboard:view",
        ]]
        view_role.permissions = view_perms

        # ========== 4. 创建菜单 ==========
        menus_data = [
            # (名称, 图标, 路径, 组件, 权限标识, 类型, 排序)
            ("系统管理", "Setting", "/system", "", "", "directory", 1),
            ("用户管理", "User", "/system/users", "system/Users.vue", "user:list", "menu", 1),
            ("角色管理", "Avatar", "/system/roles", "system/Roles.vue", "role:list", "menu", 2),
            ("菜单管理", "Menu", "/system/menus", "system/Menus.vue", "menu:list", "menu", 3),
            ("组织架构", "Tree", "/organization", "", "", "directory", 2),
            ("部门管理", "OfficeBuilding", "/organization/depts", "org/Depts.vue", "org:list", "menu", 1),
            ("数据字典", "Notebook", "/system/dict", "system/Dict.vue", "dict:list", "menu", 4),
            ("系统配置", "Operation", "/system/config", "system/Config.vue", "system:config", "menu", 5),
            ("审计日志", "List", "/system/logs", "system/Logs.vue", "log:list", "menu", 6),
            ("仪表盘", "DataBoard", "/dashboard", "dashboard/Index.vue", "dashboard:view", "menu", 3),
            ("审批管理", "Checked", "/workflow", "", "", "directory", 4),
            ("我的申请", "Edit", "/workflow/my", "workflow/MyRequests.vue", "workflow:apply", "menu", 1),
            ("待审批", "Bell", "/workflow/pending", "workflow/Pending.vue", "workflow:review", "menu", 2),
        ]

        menu_objects = {}
        for name, icon, path, component, perm_code, mtype, sort_order in menus_data:
            menu = Menu(name=name, icon=icon, path=path, component=component,
                        permission_code=perm_code, menu_type=mtype, sort_order=sort_order)
            db.add(menu)
            db.flush()
            menu_objects[name] = menu

        # 设置菜单父子关系
        menu_parent_map = {
            "用户管理": "系统管理", "角色管理": "系统管理", "菜单管理": "系统管理",
            "数据字典": "系统管理", "系统配置": "系统管理", "审计日志": "系统管理",
            "部门管理": "组织架构",
            "我的申请": "审批管理", "待审批": "审批管理",
        }
        for child_name, parent_name in menu_parent_map.items():
            if child_name in menu_objects and parent_name in menu_objects:
                menu_objects[child_name].parent_id = menu_objects[parent_name].id

        # 超管角色关联所有菜单
        admin_role.menus = list(menu_objects.values())

        # 运营角色关联部分菜单
        ops_menus = [menu_objects.get(n) for n in [
            "系统管理", "用户管理", "角色管理", "菜单管理",
            "组织架构", "部门管理", "数据字典", "仪表盘",
            "审批管理", "我的申请",
        ] if menu_objects.get(n)]
        ops_role.menus = ops_menus

        # 访客角色
        view_menus = [menu_objects.get(n) for n in [
            "仪表盘", "系统管理", "用户管理",
        ] if menu_objects.get(n)]
        view_role.menus = view_menus

        # ========== 5. 创建组织架构 ==========
        orgs_data = [
            ("星辰科技有限公司", "company", "ORG001", "张三", None),
            ("技术部", "dept", "ORG_DEPT_01", "李四", None),
            ("市场部", "dept", "ORG_DEPT_02", "王五", None),
            ("前端开发组", "position", "ORG_POS_01", "赵六", None),
            ("后端开发组", "position", "ORG_POS_02", "钱七", None),
        ]

        org_objects = {}
        parent_map = {
            "技术部": "星辰科技有限公司",
            "市场部": "星辰科技有限公司",
            "前端开发组": "技术部",
            "后端开发组": "技术部",
        }

        for name, org_type, code, leader, _ in orgs_data:
            org = Organization(
                name=name, org_type=org_type, code=code,
                leader_name=leader,
            )
            db.add(org)
            db.flush()
            org_objects[name] = org

        # 设置父子关系
        for child_name, parent_name in parent_map.items():
            if child_name in org_objects and parent_name in org_objects:
                org_objects[child_name].parent_id = org_objects[parent_name].id

        # ========== 6. 创建数据字典 ==========
        dict_sys_status = DictType(name="系统状态", code="sys_status", remark="系统通用状态")
        db.add(dict_sys_status)

        dict_gender = DictType(name="性别", code="gender", remark="用户性别")
        db.add(dict_gender)

        dict_approval = DictType(name="审批状态", code="approval_status", remark="审批流程状态")
        db.add(dict_approval)
        db.flush()

        dict_data = [
            (dict_sys_status.id, "启用", "enabled", "success", True, 1),
            (dict_sys_status.id, "禁用", "disabled", "danger", False, 2),
            (dict_gender.id, "男", "male", "", True, 1),
            (dict_gender.id, "女", "female", "", False, 2),
            (dict_gender.id, "未知", "unknown", "", False, 3),
            (dict_approval.id, "待审核", "pending", "warning", True, 1),
            (dict_approval.id, "已通过", "approved", "success", False, 2),
            (dict_approval.id, "已驳回", "rejected", "danger", False, 3),
        ]

        for type_id, label, value, css, is_default, sort in dict_data:
            db.add(DictData(
                dict_type_id=type_id, label=label, value=value,
                css_class=css, is_default=is_default, sort_order=sort,
            ))

        # ========== 7. 为用户分配角色和组织 ==========
        admin.roles = [admin_role]
        user.roles = [ops_role]

        if "星辰科技有限公司" in org_objects:
            admin.organizations = [org_objects["星辰科技有限公司"]]
        if "技术部" in org_objects:
            user.organizations = [org_objects["技术部"]]

        db.commit()
        print("✅ 种子数据创建成功！")
        print(f"   - 用户: admin/admin123 (超管), user/user123 (运营)")
        print(f"   - 角色: 超级管理员, 运营人员, 访客")
        print(f"   - 权限: {len(permissions_data)} 个")
        print(f"   - 菜单: {len(menus_data)} 个")
        print(f"   - 组织: {len(orgs_data)} 个")
        print(f"   - 字典: 3 类, {len(dict_data)} 项")

    except Exception as e:
        db.rollback()
        print(f"❌ 种子数据创建失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
