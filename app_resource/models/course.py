from datetime import datetime
from decimal import Decimal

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
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app_resource.models.course_content import CourseSectionModelMB
    from app_resource.models.enrollment import EnrollmentModelMB
    from app_resource.models.assignment import AssignmentModelMB
    from app_resource.models.course_communication import AnnouncementModelMB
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
        CheckConstraint(
            "(is_free = TRUE AND price = 0) OR "
            "(is_free = FALSE AND price > 0)",
            name="ck_courses_free_price_consistency",
        ),
        Index(
            "ix_courses_status_created_at",
            "status",
            "created_at",
        ),
        Index(
            "ix_courses_created_by",
            "created_by",
        ),
        Index(
            "ix_courses_created_at",
            "created_at",
        ),
        Index(
            "ix_courses_visibility_status",
            "visibility",
            "status",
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

    sections: Mapped[list["CourseSectionModelMB"]] = relationship(
        "CourseSectionModelMB",
        back_populates="course",
        passive_deletes=True,
    )

    enrollments: Mapped[list["EnrollmentModelMB"]] = relationship(
        "EnrollmentModelMB",
        passive_deletes=True,
    )

    assignments: Mapped[list["AssignmentModelMB"]] = relationship(
        "AssignmentModelMB",
        passive_deletes=True,
    )

    announcements: Mapped[list["AnnouncementModelMB"]] = relationship(
        "AnnouncementModelMB",
        passive_deletes=True,
    )