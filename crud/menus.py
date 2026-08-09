"""菜单 CRUD"""
from sqlalchemy.orm import Session
from models import Menu


def get_menus(db: Session) -> list[Menu]:
    return db.query(Menu).order_by(Menu.sort_order, Menu.id).all()


def get_menu(db: Session, menu_id: int) -> Menu | None:
    return db.query(Menu).filter(Menu.id == menu_id).first()


def create_menu(db: Session, **kwargs) -> Menu:
    menu = Menu(**kwargs)
    db.add(menu)
    db.commit()
    db.refresh(menu)
    return menu


def update_menu(db: Session, menu_id: int, **kwargs) -> Menu | None:
    menu = get_menu(db, menu_id)
    if not menu:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(menu, key):
            setattr(menu, key, value)
    db.commit()
    db.refresh(menu)
    return menu


def delete_menu(db: Session, menu_id: int) -> bool:
    menu = get_menu(db, menu_id)
    if not menu:
        return False
    # 同时删除子菜单
    children = db.query(Menu).filter(Menu.parent_id == menu_id).all()
    for child in children:
        db.delete(child)
    db.delete(menu)
    db.commit()
    return True


def build_menu_tree(menus: list[Menu]) -> list[dict]:
    """将菜单列表构建为树形结构"""
    menu_dict = {}
    for m in menus:
        menu_dict[m.id] = {
            "id": m.id,
            "name": m.name,
            "icon": m.icon,
            "path": m.path,
            "component": m.component,
            "permission_code": m.permission_code,
            "menu_type": m.menu_type,
            "sort_order": m.sort_order,
            "is_active": m.is_active,
            "parent_id": m.parent_id,
            "children": [],
        }

    tree = []
    for m in menus:
        node = menu_dict[m.id]
        if m.parent_id and m.parent_id in menu_dict:
            menu_dict[m.parent_id]["children"].append(node)
        else:
            tree.append(node)

    # 排序
    def sort_children(nodes):
        nodes.sort(key=lambda x: (x["sort_order"], x["id"]))
        for n in nodes:
            sort_children(n["children"])

    sort_children(tree)
    return tree
