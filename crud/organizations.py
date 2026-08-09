"""组织架构 CRUD"""
from sqlalchemy.orm import Session
from models import Organization


def get_organizations(db: Session) -> list[Organization]:
    return db.query(Organization).order_by(Organization.sort_order, Organization.id).all()


def get_organization(db: Session, org_id: int) -> Organization | None:
    return db.query(Organization).filter(Organization.id == org_id).first()


def create_organization(db: Session, **kwargs) -> Organization:
    org = Organization(**kwargs)
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


def update_organization(db: Session, org_id: int, **kwargs) -> Organization | None:
    org = get_organization(db, org_id)
    if not org:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(org, key):
            setattr(org, key, value)
    db.commit()
    db.refresh(org)
    return org


def delete_organization(db: Session, org_id: int) -> bool:
    org = get_organization(db, org_id)
    if not org:
        return False
    # 同时删除子组织
    children = db.query(Organization).filter(Organization.parent_id == org_id).all()
    for child in children:
        db.delete(child)
    db.delete(org)
    db.commit()
    return True


def build_org_tree(orgs: list[Organization]) -> list[dict]:
    """构建组织树"""
    org_dict = {}
    for o in orgs:
        org_dict[o.id] = {
            "id": o.id,
            "name": o.name,
            "org_type": o.org_type,
            "code": o.code,
            "leader_name": o.leader_name,
            "phone": o.phone,
            "sort_order": o.sort_order,
            "is_active": o.is_active,
            "parent_id": o.parent_id,
            "children": [],
        }

    tree = []
    for o in orgs:
        node = org_dict[o.id]
        if o.parent_id and o.parent_id in org_dict:
            org_dict[o.parent_id]["children"].append(node)
        else:
            tree.append(node)

    def sort_children(nodes):
        nodes.sort(key=lambda x: (x["sort_order"], x["id"]))
        for n in nodes:
            sort_children(n["children"])

    sort_children(tree)
    return tree
