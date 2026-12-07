
from datetime import datetime

from sqlalchemy import (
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


class CertificateModelMB(Base):

    __tablename__ = "certificates"

    __table_args__ = (
        UniqueConstraint(
            "certificate_number",
            name="uq_certificates_certificate_number",
        ),
        UniqueConstraint(
            "verification_code",
            name="uq_certificates_verification_code",
        ),
        UniqueConstraint(
            "student_id",
            "course_id",
            name="uq_certificates_student_course",
        ),
        CheckConstraint(
            "status IN ('active', 'revoked')",
            name="ck_certificates_status",
        ),
        Index(
            "ix_certificates_student_issued",
            "student_id",
            "issued_at",
        ),
        Index(
            "ix_certificates_course_status",
            "course_id",
            "status",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=False,
    )

    enrollment_id: Mapped[int] = mapped_column(
        ForeignKey("enrollments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    certificate_number: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    verification_code: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    certificate_file_url: Mapped[str] = mapped_column(
        String(1500),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    revocation_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
