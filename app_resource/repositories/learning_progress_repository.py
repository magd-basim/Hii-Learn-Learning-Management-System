
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.learning_progress import (
    LessonProgressModelMB,
)


class LearningProgressRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_lesson_progressMB(
        self,
        progress_data: dict,
    ):

        progress = LessonProgressModelMB(
            **progress_data
        )

        self.db.add(progress)
        self.db.flush()
        self.db.refresh(progress)

        return progress

    def get_lesson_progressMB(
        self,
        student_id: int,
        lesson_id: int,
    ):

        statement = select(
            LessonProgressModelMB
        ).where(
            LessonProgressModelMB.student_id == student_id,
            LessonProgressModelMB.lesson_id == lesson_id,
        )

        return self.db.scalar(statement)

    def get_student_course_progressMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = (
            select(LessonProgressModelMB)
            .join(
                LessonModelMB,
                LessonModelMB.id == LessonProgressModelMB.lesson_id,
            )
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .where(
                LessonProgressModelMB.student_id == student_id,
                LessonProgressModelMB.course_id == course_id,
                CourseSectionModelMB.course_id == course_id,
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
            )
            .order_by(
                CourseSectionModelMB.position.asc(),
                LessonModelMB.position.asc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_completed_lessonsMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = (
            select(LessonProgressModelMB)
            .join(
                LessonModelMB,
                LessonModelMB.id == LessonProgressModelMB.lesson_id,
            )
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .where(
                LessonProgressModelMB.student_id == student_id,
                LessonProgressModelMB.course_id == course_id,
                LessonProgressModelMB.is_completed.is_(True),
                CourseSectionModelMB.course_id == course_id,
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_course_lesson_countMB(
        self,
        course_id: int,
    ) -> int:

        statement = (
            select(func.count(LessonModelMB.id))
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .join(
                CourseModelMB,
                CourseModelMB.id == CourseSectionModelMB.course_id,
            )
            .where(
                CourseSectionModelMB.course_id == course_id,
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
                CourseModelMB.status == "published",
            )
        )

        return self.db.scalar(statement) or 0

    def get_completed_lesson_countMB(
        self,
        student_id: int,
        course_id: int,
    ) -> int:

        statement = (
            select(func.count(LessonProgressModelMB.id))
            .join(
                LessonModelMB,
                LessonModelMB.id == LessonProgressModelMB.lesson_id,
            )
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .join(
                CourseModelMB,
                CourseModelMB.id == CourseSectionModelMB.course_id,
            )
            .where(
                LessonProgressModelMB.student_id == student_id,
                LessonProgressModelMB.course_id == course_id,
                LessonProgressModelMB.is_completed.is_(True),
                CourseSectionModelMB.course_id == course_id,
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
                CourseModelMB.status == "published",
            )
        )

        return self.db.scalar(statement) or 0

    def update_lesson_progressMB(
        self,
        progress: LessonProgressModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(
                progress,
                field,
                value,
            )

        self.db.flush()
        self.db.refresh(progress)

        return progress

    def get_last_accessed_lessonMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = (
            select(
                LessonProgressModelMB,
                LessonModelMB,
            )
            .join(
                LessonModelMB,
                LessonModelMB.id == LessonProgressModelMB.lesson_id,
            )
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .where(
                LessonProgressModelMB.student_id == student_id,
                LessonProgressModelMB.course_id == course_id,
                LessonProgressModelMB.last_accessed_at.is_not(None),
                CourseSectionModelMB.course_id == course_id,
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
            )
            .order_by(
                LessonProgressModelMB.last_accessed_at.desc(),
                LessonProgressModelMB.id.desc(),
            )
            .limit(1)
        )

        result = self.db.execute(statement).first()

        if not result:
            return None

        progress, lesson = result

        return {
            "progress": progress,
            "lesson": lesson,
        }

    def get_course_progress_statisticsMB(
        self,
        course_id: int,
    ):

        statement = (
            select(
                LessonProgressModelMB.student_id,
                func.count(LessonProgressModelMB.id).label(
                    "completed_lessons"
                ),
                func.max(
                    LessonProgressModelMB.last_accessed_at
                ).label(
                    "last_accessed_at"
                ),
            )
            .join(
                LessonModelMB,
                LessonModelMB.id == LessonProgressModelMB.lesson_id,
            )
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .where(
                LessonProgressModelMB.course_id == course_id,
                LessonProgressModelMB.is_completed.is_(True),
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
            )
            .group_by(
                LessonProgressModelMB.student_id
            )
        )

        return list(
            self.db.execute(statement).all()
        )
