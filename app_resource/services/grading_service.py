from datetime import datetime, timezone
from decimal import Decimal
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    AssignmentNotFoundErrorMB,
    GradeNotFoundErrorMB,
    InvalidGradeScoreErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    SubmissionAlreadyGradedErrorMB,
    SubmissionNotFoundErrorMB,
)
from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.grade import GradeModelMB
from app_resource.models.submission import SubmissionModelMB
from app_resource.repositories.assignment_repository import (
    AssignmentRepositoryMB,
)
from app_resource.repositories.grade_repository import (
    GradeRepositoryMB,
)
from app_resource.repositories.submission_repository import (
    SubmissionRepositoryMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.enrollment_service import (
    EnrollmentServiceMB,
)
from app_resource.services.notification_event_service import (
    LMSNotificationEventServiceMB,
)

class GradingServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.grade_repository = GradeRepositoryMB(db)
        self.submission_repository = SubmissionRepositoryMB(db)
        self.assignment_repository = AssignmentRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)
        self.enrollment_service = EnrollmentServiceMB(db)

    def get_submissionMB(
        self,
        submission_id: int,
    ) -> SubmissionModelMB:

        submission = (
            self.submission_repository.get_submission_by_idMB(
                submission_id
            )
        )

        if not submission:
            raise SubmissionNotFoundErrorMB(
                "Submission not found"
            )

        return submission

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

    def get_gradeMB(
        self,
        grade_id: int,
    ) -> GradeModelMB:

        grade = self.grade_repository.get_grade_by_idMB(
            grade_id
        )

        if not grade:
            raise GradeNotFoundErrorMB(
                "Grade not found"
            )

        return grade

    def validate_grade_scoreMB(
        self,
        score: Decimal,
        max_score: Decimal,
    ) -> Decimal:

        normalized_score = Decimal(
            str(score)
        )

        normalized_max_score = Decimal(
            str(max_score)
        )

        if normalized_score < Decimal("0"):
            raise InvalidGradeScoreErrorMB(
                "Grade score cannot be negative"
            )

        if normalized_score > normalized_max_score:
            raise InvalidGradeScoreErrorMB(
                "Grade score cannot exceed assignment maximum score"
            )

        return normalized_score

    def validate_grader_accessMB(
        self,
        grader_id: int,
        course_id: int,
    ):

        course_permission = (
            self.authorization_service.check_user_permissionMB(
                user_id=grader_id,
                permission_code="submission.grade",
                scope_type="course",
                scope_id=course_id,
            )
        )

        if course_permission:
            return True

        system_permission = (
            self.authorization_service.check_user_permissionMB(
                user_id=grader_id,
                permission_code="submission.grade",
                scope_type="system",
                scope_id=None,
            )
        )

        if not system_permission:
            raise PermissionDeniedErrorMB(
                "You do not have permission to grade submissions in this course"
            )

        return True

    def grade_submissionMB(
        self,
        submission_id: int,
        grade_data,
        graded_by: int,
    ):

        try:

            submission = self.get_submissionMB(
                submission_id
            )

            assignment = self.get_assignmentMB(
                submission.assignment_id
            )

            self.validate_grader_accessMB(
                grader_id=graded_by,
                course_id=assignment.course_id,
            )

            score = self.validate_grade_scoreMB(
                score=grade_data.score,
                max_score=assignment.max_score,
            )

            existing_grade = (
                self.grade_repository.get_grade_by_submissionMB(
                    submission.id
                )
            )

            graded_at = datetime.now(
                timezone.utc
            )

            if existing_grade:

                grade = self.grade_repository.update_gradeMB(
                    grade=existing_grade,
                    update_data={
                        "score": score,
                        "feedback": grade_data.feedback,
                        "graded_by": graded_by,
                        "graded_at": graded_at,
                    },
                )

            else:

                grade = self.grade_repository.create_gradeMB({
                    "submission_id": submission.id,
                    "graded_by": graded_by,
                    "score": score,
                    "feedback": grade_data.feedback,
                    "graded_at": graded_at,
                })

            self.submission_repository.update_submission_statusMB(
                submission=submission,
                new_status="graded",
            )

            notification_event_service = (
                LMSNotificationEventServiceMB(self.db)
            )

            notification_events = [
                notification_event_service.create_user_eventMB(
                    user_id=submission.student_id,
                    title="Assignment graded",
                    message=(
                        f"Your submission for {assignment.title} has been graded."
                    ),
                    notification_type="assignment_graded",
                    related_resource_type="grade",
                    related_resource_id=grade.id,
                    event_key=(
                        f"grade:{grade.id}:graded:{graded_at.isoformat()}"
                    ),
                )
            ]

            if grade.feedback:

                notification_events.append(
                    notification_event_service.create_user_eventMB(
                        user_id=submission.student_id,
                        title="Instructor feedback available",
                        message=(
                            f"Your instructor has provided feedback for "
                            f"the assignment: {assignment.title}"
                        ),
                        notification_type="instructor_feedback",
                        related_resource_type="grade",
                        related_resource_id=grade.id,
                        event_key=(
                            f"grade:{grade.id}:feedback:{graded_at.isoformat()}"
                        ),
                    )
                )

            self.db.commit()
            self.db.refresh(grade)

            notification_event_service.send_created_notification_emailsMB(
                notification_events
            )

            return grade

        except IntegrityError:

            self.db.rollback()

            raise SubmissionAlreadyGradedErrorMB(
                "The submission already has a grade"
            )

        except Exception:

            self.db.rollback()
            raise

    def update_submission_gradeMB(
        self,
        grade_id: int,
        update_data,
        requesting_user_id: int,
    ):

        try:

            grade = self.get_gradeMB(
                grade_id
            )

            submission = self.get_submissionMB(
                grade.submission_id
            )

            assignment = self.get_assignmentMB(
                submission.assignment_id
            )

            self.validate_grader_accessMB(
                grader_id=requesting_user_id,
                course_id=assignment.course_id,
            )

            changes = update_data.model_dump(
                exclude_unset=True
            )

            if "score" in changes:

                changes["score"] = self.validate_grade_scoreMB(
                    score=changes["score"],
                    max_score=assignment.max_score,
                )

            graded_at = datetime.now(
                timezone.utc
            )

            changes["graded_by"] = requesting_user_id
            changes["graded_at"] = graded_at

            grade = self.grade_repository.update_gradeMB(
                grade=grade,
                update_data=changes,
            )

            if submission.status != "graded":

                self.submission_repository.update_submission_statusMB(
                    submission=submission,
                    new_status="graded",
                )

            notification_event_service = (
                LMSNotificationEventServiceMB(self.db)
            )

            notification_events = [
                notification_event_service.create_user_eventMB(
                    user_id=submission.student_id,
                    title="Assignment grade updated",
                    message=(
                        f"Your grade for {assignment.title} has been updated."
                    ),
                    notification_type="assignment_graded",
                    related_resource_type="grade",
                    related_resource_id=grade.id,
                    event_key=(
                        f"grade:{grade.id}:updated:{graded_at.isoformat()}"
                    ),
                )
            ]

            if grade.feedback:

                notification_events.append(
                    notification_event_service.create_user_eventMB(
                        user_id=submission.student_id,
                        title="Instructor feedback updated",
                        message=(
                            f"Your instructor has updated the feedback for "
                            f"the assignment: {assignment.title}"
                        ),
                        notification_type="instructor_feedback",
                        related_resource_type="grade",
                        related_resource_id=grade.id,
                        event_key=(
                            f"grade:{grade.id}:feedback-updated:"
                            f"{graded_at.isoformat()}"
                        ),
                    )
                )

            self.db.commit()
            self.db.refresh(grade)

            notification_event_service.send_created_notification_emailsMB(
                notification_events
            )

            return grade

        except Exception:

            self.db.rollback()
            raise

    def get_submission_gradeMB(
        self,
        submission_id: int,
        requesting_user_id: int,
    ):

        submission = self.get_submissionMB(
            submission_id
        )

        if submission.student_id != requesting_user_id:

            assignment = self.get_assignmentMB(
                submission.assignment_id
            )

            self.validate_grader_accessMB(
                grader_id=requesting_user_id,
                course_id=assignment.course_id,
            )

        grade = self.grade_repository.get_grade_by_submissionMB(
            submission_id
        )

        if not grade:
            raise GradeNotFoundErrorMB(
                "Grade has not been published for this submission"
            )

        return grade

    def get_student_course_gradesMB(
        self,
        course_id: int,
        student_id: int,
    ):

        enrollment = (
            self.enrollment_service.enrollment_repository.get_active_enrollmentMB(
                student_id=student_id,
                course_id=course_id,
            )
        )

        if not enrollment:
            raise ResourceAccessDeniedErrorMB(
                "Active course enrollment is required to view grades"
            )

        return self.grade_repository.get_student_grade_summaryMB(
            student_id=student_id,
            course_id=course_id,
        )

    def get_course_grading_overviewMB(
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

        self.validate_grader_accessMB(
            grader_id=requesting_user_id,
            course_id=course_id,
        )

        items, total = self.grade_repository.get_course_gradesMB(
            course_id=course_id,
            page=page,
            page_size=page_size,
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }