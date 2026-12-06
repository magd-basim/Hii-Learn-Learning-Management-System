from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app_resource.database.base import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app_resource.models.role import RoleModelMB
    from app_resource.models.permission import PermissionModelMB

class RolePermissionModelMB(Base):

    __tablename__ = "role_permissions"

    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    )

    permission_id: Mapped[int] = mapped_column(
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True,
    )

    role: Mapped["RoleModelMB"] = relationship(
        back_populates="role_permissions",
    )

    permission: Mapped["PermissionModelMB"] = relationship(
        back_populates="role_permissions",
    )