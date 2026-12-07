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
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app_resource.models.course import CourseModelMB
from app_resource.database.base import Base

class CourseSectionModelMB(Base):

    __tablename__ = "course_sections"

    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "position",
            name="uq_course_sections_course_position",
        ),
        CheckConstraint(
            "position > 0",
            name="ck_course_sections_position_positive",
        ),
        Index(
            "ix_course_sections_course_id",
            "course_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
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

    course: Mapped["CourseModelMB"] = relationship(
        "CourseModelMB",
        back_populates="sections",
    )

    lessons: Mapped[list["LessonModelMB"]] = relationship(
        "LessonModelMB",
        back_populates="section",
        passive_deletes=True,
        order_by="LessonModelMB.position",
    )

class LessonModelMB(Base):

    __tablename__ = "lessons"

    __table_args__ = (
        UniqueConstraint(
            "section_id",
            "position",
            name="uq_lessons_section_position",
        ),
        CheckConstraint(
            "position > 0",
            name="ck_lessons_position_positive",
        ),
        CheckConstraint(
            "duration_minutes >= 0",
            name="ck_lessons_duration_non_negative",
        ),
        CheckConstraint(
            "content_type IN ('text', 'video', 'external')",
            name="ck_lessons_content_type",
        ),
        Index(
            "ix_lessons_section_id",
            "section_id",
        ),
        Index(
            "ix_lessons_section_published_position",
            "section_id",
            "is_published",
            "position",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    section_id: Mapped[int] = mapped_column(
        ForeignKey("course_sections.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    content: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    content_type: Mapped[str] = mapped_column(
        String(20),
        default="text",
        nullable=False,
    )

    video_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_preview: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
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

    section: Mapped["CourseSectionModelMB"] = relationship(
        "CourseSectionModelMB",
        back_populates="lessons",
    )

    materials: Mapped[list["LessonMaterialModelMB"]] = relationship(
        "LessonMaterialModelMB",
        back_populates="lesson",
        passive_deletes=True,
        order_by="LessonMaterialModelMB.created_at",
    )

class LessonMaterialModelMB(Base):

    __tablename__ = "lesson_materials"

    __table_args__ = (
        CheckConstraint(
            "file_size >= 0",
            name="ck_lesson_materials_file_size_non_negative",
        ),
        Index(
            "ix_lesson_materials_lesson_id",
            "lesson_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    file_url: Mapped[str] = mapped_column(
        String(1500),
        nullable=False,
    )

    file_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    file_size: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    lesson: Mapped["LessonModelMB"] = relationship(
        "LessonModelMB",
        back_populates="materials",
    )