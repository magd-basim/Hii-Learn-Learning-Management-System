from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app_resource.database.base import Base


class RoleHierarchyModelMB(Base):

    __tablename__ = "role_hierarchy"

    __table_args__ = (
        UniqueConstraint(
            "parent_role_id",
            "child_role_id",
            name="uq_role_hierarchy_parent_child",
        ),
        CheckConstraint(
            "parent_role_id != child_role_id",
            name="ck_role_hierarchy_no_self_reference",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    parent_role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    child_role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    parent_role = relationship(
        "RoleModelMB",
        foreign_keys=[parent_role_id],
    )

    child_role = relationship(
        "RoleModelMB",
        foreign_keys=[child_role_id],
    )