
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app_resource.database.base import Base


class NotificationModelMB(Base):

    __tablename__ = "notifications"

    __table_args__ = (
        CheckConstraint(
            "notification_type IN ("
            "'enrollment_confirmation', "
            "'course_announcement', "
            "'assignment_published', "
            "'submission_confirmation', "
            "'assignment_graded', "
            "'instructor_feedback', "
            "'course_completed', "
            "'certificate_issued', "
            "'system'"
            ")",
            name="ck_notifications_type",
        ),
        UniqueConstraint(
            "user_id",
            "event_key",
            name="uq_notifications_user_event_key",
        ),
        Index(
            "ix_notifications_user_read_created",
            "user_id",
            "is_read",
            "created_at",
        ),
        Index(
            "ix_notifications_resource",
            "related_resource_type",
            "related_resource_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    notification_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    related_resource_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    related_resource_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    event_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    is_read: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    read_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
