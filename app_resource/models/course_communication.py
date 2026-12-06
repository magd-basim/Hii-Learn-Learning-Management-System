
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app_resource.database.base import Base


class AnnouncementModelMB(Base):

    __tablename__ = "announcements"

    __table_args__ = (
        Index(
            "ix_announcements_course_published_created",
            "course_id",
            "is_published",
            "created_at",
        ),
        Index(
            "ix_announcements_created_by",
            "created_by",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_published: Mapped[bool] = mapped_column(
        default=False,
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


class DiscussionThreadModelMB(Base):

    __tablename__ = "discussion_threads"

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'closed')",
            name="ck_discussion_threads_status",
        ),
        Index(
            "ix_discussion_threads_course_status_created",
            "course_id",
            "status",
            "created_at",
        ),
        Index(
            "ix_discussion_threads_lesson_id",
            "lesson_id",
        ),
        Index(
            "ix_discussion_threads_created_by",
            "created_by",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )

    lesson_id: Mapped[int | None] = mapped_column(
        ForeignKey("lessons.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="open",
        nullable=False,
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

    replies: Mapped[list["DiscussionReplyModelMB"]] = relationship(
        "DiscussionReplyModelMB",
        back_populates="thread",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="DiscussionReplyModelMB.created_at",
    )


class DiscussionReplyModelMB(Base):

    __tablename__ = "discussion_replies"

    __table_args__ = (
        Index(
            "ix_discussion_replies_thread_created",
            "thread_id",
            "created_at",
        ),
        Index(
            "ix_discussion_replies_created_by",
            "created_by",
        ),
        Index(
            "ix_discussion_replies_parent",
            "parent_reply_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    thread_id: Mapped[int] = mapped_column(
        ForeignKey("discussion_threads.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    parent_reply_id: Mapped[int | None] = mapped_column(
        ForeignKey("discussion_replies.id", ondelete="SET NULL"),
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

    thread: Mapped["DiscussionThreadModelMB"] = relationship(
        "DiscussionThreadModelMB",
        back_populates="replies",
    )

    parent_reply: Mapped["DiscussionReplyModelMB | None"] = relationship(
        "DiscussionReplyModelMB",
        remote_side="DiscussionReplyModelMB.id",
        foreign_keys=[parent_reply_id],
        back_populates="child_replies",
    )

    child_replies: Mapped[list["DiscussionReplyModelMB"]] = relationship(
        "DiscussionReplyModelMB",
        back_populates="parent_reply",
        foreign_keys=[parent_reply_id],
    )
