
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from app_resource.database.base import Base


class RecoveryCodeModelMB(Base):

    __tablename__ = "recovery_codes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    code_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index(
            "ix_recovery_codes_user_id",
            "user_id",
        ),
        Index(
            "ix_recovery_codes_code_hash",
            "code_hash",
        ),
    )
