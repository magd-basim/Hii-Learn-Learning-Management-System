from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.role_hierarchy import RoleHierarchyModelMB


class RoleHierarchyRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_role_hierarchyMB(
        self,
        parent_role_id: int,
        child_role_id: int,
    ):

        hierarchy = RoleHierarchyModelMB(
            parent_role_id=parent_role_id,
            child_role_id=child_role_id,
        )

        self.db.add(hierarchy)
        self.db.flush()
        self.db.refresh(hierarchy)

        return hierarchy

    def get_role_hierarchyMB(
        self,
        parent_role_id: int,
        child_role_id: int,
    ):

        statement = select(RoleHierarchyModelMB).where(
            RoleHierarchyModelMB.parent_role_id == parent_role_id,
            RoleHierarchyModelMB.child_role_id == child_role_id,
        )

        return self.db.scalar(statement)

    def get_child_role_idsMB(self, parent_role_id: int):

        statement = select(
            RoleHierarchyModelMB.child_role_id
        ).where(
            RoleHierarchyModelMB.parent_role_id == parent_role_id
        )

        return list(self.db.scalars(statement).all())

    def get_all_role_hierarchiesMB(self):

        statement = select(RoleHierarchyModelMB).order_by(
            RoleHierarchyModelMB.parent_role_id,
            RoleHierarchyModelMB.child_role_id,
        )

        return list(self.db.scalars(statement).all())

    def delete_role_hierarchyMB(
        self,
        hierarchy: RoleHierarchyModelMB,
    ):

        self.db.delete(hierarchy)
        self.db.flush()