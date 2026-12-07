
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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app_resource.database.base import Base


class SubmissionModelMB(Base):

    __tablename__ = "submissions"

    __table_args__ = (
        UniqueConstraint(
            "assignment_id",
            "student_id",
            "attempt_number",
            name="uq_submissions_assignment_student_attempt",
        ),
        CheckConstraint(
            "attempt_number > 0",
            name="ck_submissions_attempt_number_positive",
        ),
        CheckConstraint(
            "status IN ('submitted', 'under_review', 'graded', 'returned')",
            name="ck_submissions_status",
        ),
        Index(
            "ix_submissions_assignment_student",
            "assignment_id",
            "student_id",
        ),
        Index(
            "ix_submissions_assignment_status",
            "assignment_id",
            "status",
        ),
        Index(
            "ix_submissions_student_submitted_at",
            "student_id",
            "submitted_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    assignment_id: Mapped[int] = mapped_column(
        ForeignKey("assignments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    attempt_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    text_answer: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    is_late: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="submitted",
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

    submission_files: Mapped[list["SubmissionFileModelMB"]] = relationship(
        "SubmissionFileModelMB",
        back_populates="submission",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="SubmissionFileModelMB.created_at",
    )


class SubmissionFileModelMB(Base):

    __tablename__ = "submission_files"

    __table_args__ = (
        UniqueConstraint(
            "submission_id",
            "file_id",
            name="uq_submission_files_submission_file",
        ),
        Index(
            "ix_submission_files_file_id",
            "file_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    submission_id: Mapped[int] = mapped_column(
        ForeignKey("submissions.id", ondelete="CASCADE"),
        nullable=False,
    )

    file_id: Mapped[int] = mapped_column(
        ForeignKey("stored_files.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    submission: Mapped["SubmissionModelMB"] = relationship(
        "SubmissionModelMB",
        back_populates="submission_files",
    )
