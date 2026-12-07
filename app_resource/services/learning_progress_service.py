
from datetime import datetime, timezone
from decimal import Decimal
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    CourseNotFoundErrorMB,
    LessonNotFoundErrorMB,
    PermissionDeniedErrorMB,
    ProgressRecordNotFoundErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.learning_progress import LessonProgressModelMB
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.repositories.learning_progress_repository import (
    LearningProgressRepositoryMB,
)
from app_resource.schemas.learning_progress import (
    CourseProgressResponseSchemaMB,
    LessonProgressResponseSchemaMB,
    StudentProgressSummarySchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.course_content_service import (
    LessonServiceMB,
)


class LearningProgressServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.progress_repository = LearningProgressRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)
        self.lesson_service = LessonServiceMB(db)

    def get_courseMB(
        self,
        course_id: int,
    ):

        course = self.db.get(
            CourseModelMB,
            course_id,
        )

        if not course:
            raise CourseNotFoundErrorMB(
                "Course not found"
            )

        return course

    def get_lessonMB(
        self,
        lesson_id: int,
    ):

        lesson = self.lesson_service.get_lessonMB(
            lesson_id
        )

        if not lesson:
            raise LessonNotFoundErrorMB(
                "Lesson not found"
            )

        return lesson

    def validate_student_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ):

        enrollment = (
            self.enrollment_repository.get_active_enrollmentMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        if not enrollment:
            raise ResourceAccessDeniedErrorMB(
                "Active enrollment is required to update learning progress"
            )

        return enrollment

    def get_enrolled_lesson_contextMB(
        self,
        lesson_id: int,
        student_id: int,
    ):

        lesson = self.get_lessonMB(
            lesson_id
        )

        course = self.lesson_service.get_course_for_lessonMB(
            lesson
        )

        self.validate_student_enrollmentMB(
            student_id=student_id,
            course_id=course.id,
        )

        self.lesson_service.validate_lesson_accessMB(
            lesson=lesson,
            user_id=student_id,
        )

        return lesson, course

    def calculate_course_progress_percentageMB(
        self,
        completed_lessons: int,
        total_lessons: int,
    ) -> Decimal:

        if total_lessons <= 0:
            return Decimal("0.00")

        percentage = (
            Decimal(completed_lessons)
            / Decimal(total_lessons)
        ) * Decimal("100")

        return percentage.quantize(
            Decimal("0.01")
        )

    def record_lesson_accessMB(
        self,
        lesson_id: int,
        student_id: int,
    ):

        lesson, course = self.get_enrolled_lesson_contextMB(
            lesson_id=lesson_id,
            student_id=student_id,
        )

        accessed_at = datetime.now(
            timezone.utc
        )

        progress = self.progress_repository.get_lesson_progressMB(
            student_id=student_id,
            lesson_id=lesson_id,
        )

        try:

            if progress:

                progress = (
                    self.progress_repository.update_lesson_progressMB(
                        progress=progress,
                        update_data={
                            "last_accessed_at": accessed_at,
                        },
                    )
                )

            else:

                progress = (
                    self.progress_repository.create_lesson_progressMB({
                        "student_id": student_id,
                        "lesson_id": lesson.id,
                        "course_id": course.id,
                        "is_completed": False,
                        "completed_at": None,
                        "last_accessed_at": accessed_at,
                    })
                )

            self.db.commit()
            self.db.refresh(progress)

            return progress

        except IntegrityError:

            self.db.rollback()

            # Another request may have created the progress record.
            progress = self.progress_repository.get_lesson_progressMB(
                student_id=student_id,
                lesson_id=lesson_id,
            )

            if not progress:
                raise

            progress = (
                self.progress_repository.update_lesson_progressMB(
                    progress=progress,
                    update_data={
                        "last_accessed_at": accessed_at,
                    },
                )
            )

            self.db.commit()

            return progress

        except Exception:

            self.db.rollback()
            raise

    def mark_lesson_as_completedMB(
        self,
        lesson_id: int,
        student_id: int,
    ):

        lesson, course = self.get_enrolled_lesson_contextMB(
            lesson_id=lesson_id,
            student_id=student_id,
        )

        completed_at = datetime.now(
            timezone.utc
        )

        progress = self.progress_repository.get_lesson_progressMB(
            student_id=student_id,
            lesson_id=lesson_id,
        )

        try:

            if progress:

                update_data = {
                    "last_accessed_at": completed_at,
                }

                if not progress.is_completed:

                    update_data.update({
                        "is_completed": True,
                        "completed_at": completed_at,
                    })

                progress = (
                    self.progress_repository.update_lesson_progressMB(
                        progress=progress,
                        update_data=update_data,
                    )
                )

            else:

                progress = (
                    self.progress_repository.create_lesson_progressMB({
                        "student_id": student_id,
                        "lesson_id": lesson.id,
                        "course_id": course.id,
                        "is_completed": True,
                        "completed_at": completed_at,
                        "last_accessed_at": completed_at,
                    })
                )

            self.db.commit()
            self.db.refresh(progress)

            return progress

        except IntegrityError:

            self.db.rollback()

            progress = self.progress_repository.get_lesson_progressMB(
                student_id=student_id,
                lesson_id=lesson_id,
            )

            if not progress:
                raise

            progress = (
                self.progress_repository.update_lesson_progressMB(
                    progress=progress,
                    update_data={
                        "is_completed": True,
                        "completed_at": completed_at,
                        "last_accessed_at": completed_at,
                    },
                )
            )

            self.db.commit()

            return progress

        except Exception:

            self.db.rollback()
            raise

    def mark_lesson_as_incompleteMB(
        self,
        lesson_id: int,
        student_id: int,
    ):

        lesson, course = self.get_enrolled_lesson_contextMB(
            lesson_id=lesson_id,
            student_id=student_id,
        )

        progress = self.progress_repository.get_lesson_progressMB(
            student_id=student_id,
            lesson_id=lesson_id,
        )

        if not progress:
            raise ProgressRecordNotFoundErrorMB(
                "Lesson progress record was not found"
            )

        if (
            progress.student_id != student_id
            or progress.course_id != course.id
        ):
            raise ResourceAccessDeniedErrorMB(
                "You cannot modify another student's progress"
            )

        try:

            progress = (
                self.progress_repository.update_lesson_progressMB(
                    progress=progress,
                    update_data={
                        "is_completed": False,
                        "completed_at": None,
                    },
                )
            )

            self.db.commit()
            self.db.refresh(progress)

            return progress

        except Exception:

            self.db.rollback()
            raise

    def get_student_course_progressMB(
        self,
        course_id: int,
        student_id: int,
    ):

        course = self.get_courseMB(
            course_id
        )

        self.validate_student_enrollmentMB(
            student_id=student_id,
            course_id=course_id,
        )

        if course.status != "published":
            raise ResourceAccessDeniedErrorMB(
                "Course progress is not available"
            )

        total_lessons = (
            self.progress_repository.get_course_lesson_countMB(
                course_id
            )
        )

        completed_lessons = (
            self.progress_repository.get_completed_lesson_countMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        progress_records = (
            self.progress_repository.get_student_course_progressMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        last_access = (
            self.progress_repository.get_last_accessed_lessonMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        last_lesson_id = None
        last_lesson_title = None
        last_accessed_at = None

        if last_access:

            last_lesson_id = last_access["lesson"].id
            last_lesson_title = last_access["lesson"].title
            last_accessed_at = (
                last_access["progress"].last_accessed_at
            )

        return CourseProgressResponseSchemaMB(
            course_id=course.id,
            course_title=course.title,
            total_lessons=total_lessons,
            completed_lessons=completed_lessons,
            progress_percentage=(
                self.calculate_course_progress_percentageMB(
                    completed_lessons=completed_lessons,
                    total_lessons=total_lessons,
                )
            ),
            last_accessed_lesson_id=last_lesson_id,
            last_accessed_lesson_title=last_lesson_title,
            last_accessed_at=last_accessed_at,
            lesson_progress=progress_records,
        )

    def get_student_learning_overviewMB(
        self,
        student_id: int,
    ):

        page = 1
        page_size = 100
        all_enrollments = []

        while True:

            enrollments, total = (
                self.enrollment_repository.get_student_enrollmentsMB(
                    student_id=student_id,
                    page=page,
                    page_size=page_size,
                    status="active",
                )
            )

            all_enrollments.extend(
                enrollments
            )

            if len(all_enrollments) >= total:
                break

            page += 1

        overview = []

        for enrollment in all_enrollments:

            try:

                course_progress = (
                    self.get_student_course_progressMB(
                        course_id=enrollment.course_id,
                        student_id=student_id,
                    )
                )

                overview.append(
                    course_progress
                )

            except ResourceAccessDeniedErrorMB:
                continue

        return overview

    def get_last_accessed_lessonMB(
        self,
        course_id: int,
        student_id: int,
    ):

        self.get_courseMB(course_id)

        self.validate_student_enrollmentMB(
            student_id=student_id,
            course_id=course_id,
        )

        result = self.progress_repository.get_last_accessed_lessonMB(
            student_id=student_id,
            course_id=course_id,
        )

        if not result:
            return None

        return {
            "lesson_id": result["lesson"].id,
            "lesson_title": result["lesson"].title,
            "last_accessed_at": (
                result["progress"].last_accessed_at
            ),
        }

    def validate_course_progress_view_permissionMB(
        self,
        requesting_user_id: int,
        course_id: int,
    ):

        if self.authorization_service.check_user_roleMB(
            user_id=requesting_user_id,
            role_code="instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        if self.authorization_service.check_user_roleMB(
            user_id=requesting_user_id,
            role_code="assistant_instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        if self.authorization_service.check_user_permissionMB(
            user_id=requesting_user_id,
            permission_code="course.read",
            scope_type="system",
            scope_id=None,
        ):
            return True

        raise PermissionDeniedErrorMB(
            "You do not have permission to view student course progress"
        )

    def get_course_student_progressMB(
        self,
        course_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError(
                "Invalid pagination values"
            )

        self.get_courseMB(course_id)

        self.validate_course_progress_view_permissionMB(
            requesting_user_id=requesting_user_id,
            course_id=course_id,
        )

        course_total_lessons = (
            self.progress_repository.get_course_lesson_countMB(
                course_id
            )
        )

        students, total_students = (
            self.enrollment_repository.get_course_studentsMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
                status="active",
            )
        )

        items = []

        for enrollment, student in students:

            completed_lessons = (
                self.progress_repository.get_completed_lesson_countMB(
                    student_id=student.id,
                    course_id=course_id,
                )
            )

            last_access = (
                self.progress_repository.get_last_accessed_lessonMB(
                    student_id=student.id,
                    course_id=course_id,
                )
            )

            last_accessed_at = None

            if last_access:

                last_accessed_at = (
                    last_access["progress"].last_accessed_at
                )

            items.append(
                StudentProgressSummarySchemaMB(
                    student_id=student.id,
                    username=student.username,
                    email=student.email,
                    total_lessons=course_total_lessons,
                    completed_lessons=completed_lessons,
                    progress_percentage=(
                        self.calculate_course_progress_percentageMB(
                            completed_lessons=completed_lessons,
                            total_lessons=course_total_lessons,
                        )
                    ),
                    last_accessed_at=last_accessed_at,
                )
            )

        return {
            "items": items,
            "total": total_students,
            "page": page,
            "page_size": page_size,
            "pages": (
                ceil(total_students / page_size)
                if total_students
                else 0
            ),
        }
