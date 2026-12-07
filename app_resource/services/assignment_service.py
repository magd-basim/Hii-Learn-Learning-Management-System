from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    AssignmentNotAvailableErrorMB,
    AssignmentNotFoundErrorMB,
    CourseNotFoundErrorMB,
    LessonNotFoundErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.course import CourseModelMB
from app_resource.repositories.assignment_repository import (
    AssignmentRepositoryMB,
)
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.schemas.assignment import (
    AssignmentCreateSchemaMB,
    AssignmentUpdateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.notification_event_service import (
    LMSNotificationEventServiceMB,
)

class AssignmentServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.assignment_repository = AssignmentRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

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

    def get_assignmentMB(
        self,
        assignment_id: int,
    ) -> AssignmentModelMB:

        assignment = (
            self.assignment_repository.get_assignment_by_idMB(
                assignment_id
            )
        )

        if not assignment:
            raise AssignmentNotFoundErrorMB(
                "Assignment not found"
            )

        return assignment

    def check_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ) -> bool:

        course_permission = (
            self.authorization_service.check_user_permissionMB(
                user_id=user_id,
                permission_code=permission_code,
                scope_type="course",
                scope_id=course_id,
            )
        )

        if course_permission:
            return True

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
            scope_id=None,
        )

    def is_course_staffMB(
        self,
        user_id: int,
        course_id: int,
    ) -> bool:

        if self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        if self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="assistant_instructor",
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code="assignment.read",
            scope_type="system",
            scope_id=None,
        )

    def require_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ):

        if not self.check_course_permissionMB(
            user_id=user_id,
            course_id=course_id,
            permission_code=permission_code,
        ):
            raise PermissionDeniedErrorMB(
                "You do not have permission to manage this assignment"
            )

    def require_lesson_course_relationshipMB(
        self,
        lesson_id: int | None,
        course_id: int,
    ):

        if lesson_id is None:
            return

        if not self.assignment_repository.lesson_belongs_to_courseMB(
            lesson_id=lesson_id,
            course_id=course_id,
        ):
            raise LessonNotFoundErrorMB(
                "The selected lesson does not belong to this course"
            )

    def create_assignmentMB(
        self,
        course_id: int,
        assignment_data: AssignmentCreateSchemaMB,
        created_by: int,
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            user_id=created_by,
            course_id=course_id,
            permission_code="assignment.create",
        )

        self.require_lesson_course_relationshipMB(
            lesson_id=assignment_data.lesson_id,
            course_id=course_id,
        )

        assignment_values = assignment_data.model_dump()

        assignment_values.update({
            "course_id": course_id,
            "created_by": created_by,
            "status": "draft",
        })

        try:

            assignment = (
                self.assignment_repository.create_assignmentMB(
                    assignment_values
                )
            )

            self.db.commit()
            self.db.refresh(assignment)

            return assignment

        except IntegrityError:

            self.db.rollback()

            raise AssignmentNotAvailableErrorMB(
                "Assignment data conflicts with existing records"
            )

        except Exception:

            self.db.rollback()
            raise

    def validate_assignment_accessMB(
        self,
        assignment: AssignmentModelMB,
        student_id: int,
    ):

        course = self.get_courseMB(
            assignment.course_id
        )

        enrollment = (
            self.enrollment_repository.get_active_enrollmentMB(
                student_id=student_id,
                course_id=assignment.course_id,
            )
        )

        if not enrollment:
            raise ResourceAccessDeniedErrorMB(
                "Active enrollment is required to access this assignment"
            )

        if (
            course.status != "published"
            or assignment.status != "published"
        ):
            raise AssignmentNotAvailableErrorMB(
                "This assignment is not available to students"
            )

        return assignment

    def get_assignment_detailsMB(
        self,
        assignment_id: int,
        requesting_user_id: int,
    ):

        assignment = self.get_assignmentMB(
            assignment_id
        )

        if self.is_course_staffMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
        ):
            return assignment

        return self.validate_assignment_accessMB(
            assignment=assignment,
            student_id=requesting_user_id,
        )

    def get_course_assignmentsMB(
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

        course = self.get_courseMB(course_id)

        is_course_staff = self.is_course_staffMB(
            user_id=requesting_user_id,
            course_id=course_id,
        )

        if is_course_staff:

            published_only = False

        else:

            enrollment = (
                self.enrollment_repository.get_active_enrollmentMB(
                    student_id=requesting_user_id,
                    course_id=course_id,
                )
            )

            if not enrollment:
                raise ResourceAccessDeniedErrorMB(
                    "Active enrollment is required to view course assignments"
                )

            if course.status != "published":
                raise AssignmentNotAvailableErrorMB(
                    "Assignments are not available for this course"
                )

            published_only = True

        items, total = (
            self.assignment_repository.get_assignments_by_courseMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
                published_only=published_only,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def update_assignmentMB(
        self,
        assignment_id: int,
        update_data: AssignmentUpdateSchemaMB,
        requesting_user_id: int,
    ):

        assignment = self.get_assignmentMB(
            assignment_id
        )

        self.require_course_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
            permission_code="assignment.update",
        )

        if assignment.status == "closed":
            raise AssignmentNotAvailableErrorMB(
                "Closed assignments cannot be updated"
            )

        changes = update_data.model_dump(
            exclude_unset=True
        )

        if not changes:
            return assignment

        if self.assignment_repository.has_submissionsMB(
            assignment.id
        ):
            raise AssignmentNotAvailableErrorMB(
                "Assignment settings cannot be changed after submissions exist"
            )

        if "lesson_id" in changes:
            self.require_lesson_course_relationshipMB(
                lesson_id=changes["lesson_id"],
                course_id=assignment.course_id,
            )

        try:

            assignment = (
                self.assignment_repository.update_assignmentMB(
                    assignment=assignment,
                    update_data=changes,
                )
            )

            self.db.commit()
            self.db.refresh(assignment)

            return assignment

        except IntegrityError:

            self.db.rollback()

            raise AssignmentNotAvailableErrorMB(
                "Assignment update conflicts with existing records"
            )

        except Exception:

            self.db.rollback()
            raise

    def publish_assignmentMB(
        self,
        assignment_id: int,
        requesting_user_id: int,
    ):

        assignment = self.get_assignmentMB(
            assignment_id
        )

        self.require_course_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
            permission_code="assignment.update",
        )

        if assignment.status == "closed":
            raise AssignmentNotAvailableErrorMB(
                "Closed assignments cannot be published again"
            )

        if not assignment.title.strip():
            raise AssignmentNotAvailableErrorMB(
                "Assignment title is required before publishing"
            )

        if not assignment.instructions.strip():
            raise AssignmentNotAvailableErrorMB(
                "Assignment instructions are required before publishing"
            )

        if assignment.max_score <= 0 or assignment.max_attempts <= 0:
            raise AssignmentNotAvailableErrorMB(
                "Assignment settings are invalid"
            )

        notification_event_service = (
            LMSNotificationEventServiceMB(self.db)
        )

        try:

            assignment = (
                self.assignment_repository.update_assignment_statusMB(
                    assignment=assignment,
                    new_status="published",
                )
            )

            notification_events = (
                notification_event_service.create_course_eventMB(
                    course_id=assignment.course_id,
                    title=f"New assignment: {assignment.title}",
                    message=(
                        f"A new assignment has been published: {assignment.title}"
                    ),
                    notification_type="assignment_published",
                    related_resource_type="assignment",
                    related_resource_id=assignment.id,
                    event_key=f"assignment:{assignment.id}:published",
                )
            )

            self.db.commit()
            self.db.refresh(assignment)

            notification_event_service.send_created_notification_emailsMB(
                notification_events
            )

            return assignment

        except Exception:

            self.db.rollback()
            raise

    def close_assignmentMB(
        self,
        assignment_id: int,
        requesting_user_id: int,
    ):

        assignment = self.get_assignmentMB(
            assignment_id
        )

        self.require_course_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
            permission_code="assignment.update",
        )

        if assignment.status == "closed":
            return assignment

        try:

            assignment = (
                self.assignment_repository.update_assignment_statusMB(
                    assignment=assignment,
                    new_status="closed",
                )
            )

            self.db.commit()
            self.db.refresh(assignment)

            return assignment

        except Exception:

            self.db.rollback()
            raise

    def delete_assignmentMB(
        self,
        assignment_id: int,
        requesting_user_id: int,
    ):

        assignment = self.get_assignmentMB(
            assignment_id
        )

        self.require_course_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
            permission_code="assignment.delete",
        )

        if self.assignment_repository.has_submissionsMB(
            assignment.id
        ):
            raise AssignmentNotAvailableErrorMB(
                "Assignments with historical submissions cannot be deleted. Close the assignment instead."
            )

        try:

            self.assignment_repository.delete_assignmentMB(
                assignment
            )

            self.db.commit()

        except IntegrityError:

            self.db.rollback()

            raise AssignmentNotAvailableErrorMB(
                "Assignment cannot be deleted because related records exist"
            )

        except Exception:

            self.db.rollback()
            raise