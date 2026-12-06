from decimal import Decimal
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app_resource.database.base import Base


class CourseModelMB(Base):

    __tablename__ = "courses"

    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="ck_courses_price_non_negative",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="ck_courses_status",
        ),
        CheckConstraint(
            "visibility IN ('public', 'unlisted', 'private')",
            name="ck_courses_visibility",
        ),
        CheckConstraint(
            "level IN ('beginner', 'intermediate', 'advanced', 'all_levels')",
            name="ck_courses_level",
        ),
        Index("ix_courses_status_created_at", "status", "created_at"),
        Index("ix_courses_created_by", "created_by"),
        Index("ix_courses_visibility_status", "visibility", "status"),

        CheckConstraint(
            "(is_free = TRUE AND price = 0) OR "
            "(is_free = FALSE AND price > 0)",
            name="ck_courses_free_price_consistency",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(220),
        unique=True,
        nullable=False,
        index=True,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    short_description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    thumbnail_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    level: Mapped[str] = mapped_column(
        String(30),
        default="all_levels",
        nullable=False,
    )

    language: Mapped[str] = mapped_column(
        String(10),
        default="ar",
        nullable=False,
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
         default=Decimal("0.00"),
        nullable=False,
    )

    is_free: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",
        nullable=False,
    )

    visibility: Mapped[str] = mapped_column(
        String(20),
        default="private",
        nullable=False,
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
