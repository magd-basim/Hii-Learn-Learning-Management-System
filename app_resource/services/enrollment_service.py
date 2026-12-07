from datetime import datetime, timezone
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    InactiveUserErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.repositories.course_repository import CourseRepositoryMB
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.schemas.enrollment import (
    EnrollmentStatusUpdateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.notification_event_service import (
    LMSNotificationEventServiceMB,
)

class EnrollmentServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.course_repository = CourseRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.role_repository = RoleRepositoryMB(db)
        self.user_repository = UserRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

    def get_courseMB(self, course_id: int):

        course = self.course_repository.get_course_by_idMB(
            course_id
        )

        if not course:
            raise UserNotFoundErrorMB("Course not found")

        return course

    def get_studentMB(self, student_id: int):

        student = self.user_repository.get_user_by_idMB(
            student_id
        )

        if not student:
            raise UserNotFoundErrorMB("Student not found")

        if not student.is_active:
            raise InactiveUserErrorMB(
                "Inactive users cannot enroll in courses"
            )

        return student

    def get_student_roleMB(self):

        student_role = self.role_repository.get_role_by_codeMB(
            "student"
        )

        if (
            not student_role
            or not student_role.is_active
            or student_role.scope_type != "course"
        ):
            raise UserNotFoundErrorMB(
                "Active course Student role was not found"
            )

        return student_role

    def get_student_role_assignmentMB(
        self,
        student_id: int,
        course_id: int,
    ):

        student_role = self.get_student_roleMB()

        return self.role_repository.get_user_role_assignmentMB(
            user_id=student_id,
            role_id=student_role.id,
            scope_key=f"course:{course_id}",
        )

    def activate_student_roleMB(
        self,
        student_id: int,
        course_id: int,
        assigned_by_user_id: int,
    ):

        student_role = self.get_student_roleMB()

        existing_assignment = (
            self.get_student_role_assignmentMB(
                student_id,
                course_id,
            )
        )

        assignment_data = {
            "user_id": student_id,
            "role_id": student_role.id,
            "scope_type": "course",
            "scope_id": course_id,
            "scope_key": f"course:{course_id}",
            "assigned_by_user_id": assigned_by_user_id,
            "starts_at": datetime.now(timezone.utc),
            "expires_at": None,
            "is_active": True,
        }

        if existing_assignment:

            return self.role_repository.update_user_role_assignmentMB(
                existing_assignment,
                assignment_data,
            )

        return self.role_repository.create_user_role_assignmentMB(
            assignment_data
        )

    def deactivate_student_roleMB(
        self,
        student_id: int,
        course_id: int,
    ):

        assignment = self.get_student_role_assignmentMB(
            student_id,
            course_id,
        )

        if assignment and assignment.is_active:

            self.role_repository.update_user_role_assignmentMB(
                assignment,
                {
                    "is_active": False,
                },
            )

        return assignment

    def require_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ):

        allowed = self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

        if not allowed:
            raise PermissionDeniedErrorMB(
                "You do not have permission to manage this course enrollment"
            )

    def enroll_student_in_courseMB(
        self,
        course_id: int,
        student_id: int,
    ):

        course = self.get_courseMB(course_id)
        student = self.get_studentMB(student_id)

        if course.status != "published":
            raise ValueError(
                "Students can enroll only in published courses"
            )

        if course.visibility not in ("public", "unlisted"):
            raise PermissionDeniedErrorMB(
                "This course requires an authorized invitation"
            )

        existing_enrollment = (
            self.enrollment_repository.get_student_course_enrollmentMB(
                student_id,
                course_id,
            )
        )

        if (
            existing_enrollment
            and existing_enrollment.status != "cancelled"
        ):
            raise UserAlreadyExistsErrorMB(
                "Student already has an enrollment record for this course"
            )

        current_time = datetime.now(timezone.utc)

        if course.is_free:

            enrollment_status = "active"
            activated_at = current_time

        else:

            enrollment_status = "pending"
            activated_at = None

        enrollment_data = {
            "student_id": student.id,
            "course_id": course.id,
            "status": enrollment_status,
            "activated_at": activated_at,
            "completed_at": None,
            "cancelled_at": None,
        }

        notification_event_service = None
        notification_events = []

        try:

            if existing_enrollment:

                enrollment = (
                    self.enrollment_repository.update_enrollment_statusMB(
                        existing_enrollment,
                        enrollment_data,
                    )
                )

            else:

                enrollment = (
                    self.enrollment_repository.create_enrollmentMB(
                        enrollment_data
                    )
                )

            if enrollment_status == "active":

                self.activate_student_roleMB(
                    student_id=student.id,
                    course_id=course.id,
                    assigned_by_user_id=student.id,
                )

                notification_event_service = (
                    LMSNotificationEventServiceMB(self.db)
                )

                notification_events.append(
                    notification_event_service.create_user_eventMB(
                        user_id=student.id,
                        title="Enrollment confirmed",
                        message=(
                            f"You are now enrolled in the course: {course.title}"
                        ),
                        notification_type="enrollment_confirmation",
                        related_resource_type="course",
                        related_resource_id=course.id,
                        event_key=f"enrollment:{enrollment.id}:active",
                    )
                )

            self.db.commit()
            self.db.refresh(enrollment)

            if notification_event_service:
                notification_event_service.send_created_notification_emailsMB(
                    notification_events
                )

            return enrollment

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Student already has an enrollment in this course"
            )

        except Exception:
            self.db.rollback()
            raise

    def get_student_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
        requesting_user_id: int,
    ):

        if student_id != requesting_user_id:
            raise ResourceAccessDeniedErrorMB(
                "You cannot access another student's enrollment"
            )

        enrollment = (
            self.enrollment_repository.get_student_course_enrollmentMB(
                student_id,
                course_id,
            )
        )

        if not enrollment:
            raise UserNotFoundErrorMB(
                "Student enrollment not found"
            )

        return enrollment

    def get_student_coursesMB(
        self,
        student_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
    ):

        if page < 1:
            raise ValueError("Page must be greater than zero")

        if page_size < 1 or page_size > 100:
            raise ValueError(
                "Page size must be between 1 and 100"
            )

        allowed_statuses = {
            "pending",
            "active",
            "completed",
            "cancelled",
        }

        if status and status not in allowed_statuses:
            raise ValueError("Invalid enrollment status")

        items, total = (
            self.enrollment_repository.get_student_enrollmentsMB(
                student_id=student_id,
                page=page,
                page_size=page_size,
                status=status,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_course_enrollmentsMB(
        self,
        course_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            requesting_user_id,
            course_id,
            "enrollment.read",
        )

        if page < 1:
            raise ValueError("Page must be greater than zero")

        if page_size < 1 or page_size > 100:
            raise ValueError(
                "Page size must be between 1 and 100"
            )

        items, total = (
            self.enrollment_repository.get_course_enrollmentsMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
                status=status,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_course_studentsMB(
        self,
        course_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = "active",
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            requesting_user_id,
            course_id,
            "enrollment.read",
        )

        if page < 1:
            raise ValueError("Page must be greater than zero")

        if page_size < 1 or page_size > 100:
            raise ValueError(
                "Page size must be between 1 and 100"
            )

        rows, total = (
            self.enrollment_repository.get_course_studentsMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
                status=status,
            )
        )

        items = [
            {
                "enrollment_id": enrollment.id,
                "student_id": student.id,
                "username": student.username,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name,
                "status": enrollment.status,
                "enrolled_at": enrollment.enrolled_at,
                "activated_at": enrollment.activated_at,
            }
            for enrollment, student in rows
        ]

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def cancel_student_enrollmentMB(
        self,
        enrollment_id: int,
        requesting_user_id: int,
    ):

        enrollment = (
            self.enrollment_repository.get_enrollment_by_idMB(
                enrollment_id
            )
        )

        if not enrollment:
            raise UserNotFoundErrorMB(
                "Enrollment not found"
            )

        is_owner = (
            enrollment.student_id == requesting_user_id
        )

        if not is_owner:

            self.require_course_permissionMB(
                requesting_user_id,
                enrollment.course_id,
                "enrollment.update",
            )

        if enrollment.status in ("cancelled", "completed"):
            raise ValueError(
                "This enrollment cannot be cancelled"
            )

        try:

            self.enrollment_repository.update_enrollment_statusMB(
                enrollment,
                {
                    "status": "cancelled",
                    "cancelled_at": datetime.now(timezone.utc),
                },
            )

            self.deactivate_student_roleMB(
                student_id=enrollment.student_id,
                course_id=enrollment.course_id,
            )

            self.db.commit()
            self.db.refresh(enrollment)

            return enrollment

        except Exception:
            self.db.rollback()
            raise

    def update_enrollment_statusMB(
        self,
        enrollment_id: int,
        status_data: EnrollmentStatusUpdateSchemaMB,
        requesting_user_id: int,
    ):

        enrollment = (
            self.enrollment_repository.get_enrollment_by_idMB(
                enrollment_id
            )
        )

        if not enrollment:
            raise UserNotFoundErrorMB(
                "Enrollment not found"
            )

        self.require_course_permissionMB(
            requesting_user_id,
            enrollment.course_id,
            "enrollment.update",
        )

        course = self.get_courseMB(enrollment.course_id)
        new_status = status_data.status

        if enrollment.status == "completed":
            raise ValueError(
                "Completed enrollments cannot be modified"
            )

        if new_status == "active" and not course.is_free:
            raise ValueError(
                "Paid course enrollment requires verified payment"
            )

        if new_status == "cancelled":
            return self.cancel_student_enrollmentMB(
                enrollment_id,
                requesting_user_id,
            )

        if new_status == "active":

            if course.status != "published":
                raise ValueError(
                    "Cannot activate enrollment in an unpublished course"
                )

            try:

                self.enrollment_repository.update_enrollment_statusMB(
                    enrollment,
                    {
                        "status": "active",
                        "activated_at": datetime.now(timezone.utc),
                        "cancelled_at": None,
                    },
                )

                self.activate_student_roleMB(
                    student_id=enrollment.student_id,
                    course_id=enrollment.course_id,
                    assigned_by_user_id=requesting_user_id,
                )

                self.db.commit()
                self.db.refresh(enrollment)

                return enrollment

            except Exception:
                self.db.rollback()
                raise

        raise ValueError("Unsupported enrollment status")

    def validate_student_course_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ) -> bool:

        enrollment = (
            self.enrollment_repository.get_active_enrollmentMB(
                student_id,
                course_id,
            )
        )

        return enrollment is not None

    def get_course_enrollment_statisticsMB(
        self,
        course_id: int,
        requesting_user_id: int,
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            requesting_user_id,
            course_id,
            "enrollment.read",
        )

        return {
            "course_id": course_id,
            "total": self.enrollment_repository.count_course_enrollmentsMB(
                course_id
            ),
            "pending": self.enrollment_repository.count_course_enrollmentsMB(
                course_id,
                "pending",
            ),
            "active": self.enrollment_repository.count_course_enrollmentsMB(
                course_id,
                "active",
            ),
            "completed": self.enrollment_repository.count_course_enrollmentsMB(
                course_id,
                "completed",
            ),
            "cancelled": self.enrollment_repository.count_course_enrollmentsMB(
                course_id,
                "cancelled",
            ),
        }