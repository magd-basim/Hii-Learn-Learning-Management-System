
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Index,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app_resource.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app_resource.models.refresh_token import RefreshTokenModelMB
    from app_resource.models.user_profile import UserProfileModelMB
    from app_resource.models.email_verification_token import EmailVerificationTokenModelMB
    from app_resource.models.password_reset_token import PasswordResetTokenModelMB
    
class UserModelMB(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    hashed_password: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    is_locked: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    failed_login_attempts: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    profile: Mapped["UserProfileModelMB"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    refresh_tokens: Mapped[list["RefreshTokenModelMB"]] = relationship(
    back_populates="user",
    cascade="all, delete-orphan"
)
    
    email_verification_tokens = relationship(
      "EmailVerificationTokenModelMB",
       back_populates="user",
       cascade="all, delete-orphan",
       passive_deletes=True,
      )


    password_reset_tokens: Mapped[
     list["PasswordResetTokenModelMB"]
 ] = relationship(
     back_populates="user",
     cascade="all, delete-orphan",
     passive_deletes=True
     )
