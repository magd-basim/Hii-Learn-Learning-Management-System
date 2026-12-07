from datetime import datetime, timezone
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    AssignmentNotAvailableErrorMB,
    AssignmentNotFoundErrorMB,
    FileNotFoundErrorMB,
    InvalidSubmissionErrorMB,
    LateSubmissionNotAllowedErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    SubmissionLimitExceededErrorMB,
    SubmissionNotFoundErrorMB,
)
from app_resource.models.submission import SubmissionModelMB
from app_resource.repositories.assignment_repository import (
    AssignmentRepositoryMB,
)
from app_resource.repositories.submission_repository import (
    SubmissionFileRepositoryMB,
    SubmissionRepositoryMB,
)
from app_resource.schemas.submission import (
    SubmissionCreateSchemaMB,
    SubmissionUpdateSchemaMB,
)
from app_resource.services.assignment_service import (
    AssignmentServiceMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.file_service import FileServiceMB
from app_resource.services.notification_event_service import (
    LMSNotificationEventServiceMB,
)

class SubmissionServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.assignment_repository = AssignmentRepositoryMB(db)
        self.submission_repository = SubmissionRepositoryMB(db)
        self.submission_file_repository = SubmissionFileRepositoryMB(db)
        self.assignment_service = AssignmentServiceMB(db)
        self.authorization_service = AuthorizationServiceMB(db)
        self.file_service = FileServiceMB(db)

    def get_assignment_for_submissionMB(
        self,
        assignment_id: int,
    ):

        assignment = (
            self.assignment_repository.get_assignment_for_updateMB(
                assignment_id
            )
        )

        if not assignment:
            raise AssignmentNotFoundErrorMB(
                "Assignment not found"
            )

        return assignment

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

    def validate_submission_deadlineMB(
        self,
        assignment,
        submitted_at: datetime,
    ) -> bool:

        if assignment.due_date is None:
            return False

        due_date = assignment.due_date

        if due_date.tzinfo is None:
            due_date = due_date.replace(
                tzinfo=timezone.utc
            )

        is_late = submitted_at > due_date

        if is_late and not assignment.allow_late_submission:
            raise LateSubmissionNotAllowedErrorMB(
                "The assignment deadline has passed"
            )

        return is_late

    def validate_submission_ownershipMB(
        self,
        submission: SubmissionModelMB,
        student_id: int,
    ):

        if submission.student_id != student_id:
            raise ResourceAccessDeniedErrorMB(
                "You cannot access another student's submission"
            )

        return True

    def require_submission_read_permissionMB(
        self,
        user_id: int,
        course_id: int,
    ):

        course_permission = (
            self.authorization_service.check_user_permissionMB(
                user_id=user_id,
                permission_code="submission.read",
                scope_type="course",
                scope_id=course_id,
            )
        )

        if course_permission:
            return True

        system_permission = (
            self.authorization_service.check_user_permissionMB(
                user_id=user_id,
                permission_code="submission.read",
                scope_type="system",
                scope_id=None,
            )
        )

        if not system_permission:
            raise PermissionDeniedErrorMB(
                "You do not have permission to view course submissions"
            )

        return True

    def validate_file_ownershipMB(
        self,
        file_ids: list[int],
        student_id: int,
    ):

        for file_id in file_ids:

            stored_file = self.file_service.get_fileMB(
                file_id
            )

            if not self.file_service.validate_file_ownershipMB(
                stored_file=stored_file,
                user_id=student_id,
            ):
                raise ResourceAccessDeniedErrorMB(
                    "Every submission file must be uploaded by the submitting student"
                )

    def create_submission_file_recordsMB(
        self,
        submission_id: int,
        file_ids: list[int],
    ):

        for file_id in file_ids:

            self.submission_file_repository.create_submission_fileMB({
                "submission_id": submission_id,
                "file_id": file_id,
            })

    def submit_assignmentMB(
        self,
        assignment_id: int,
        submission_data: SubmissionCreateSchemaMB,
        student_id: int,
    ):

        try:

            assignment = self.get_assignment_for_submissionMB(
                assignment_id
            )

            self.assignment_service.validate_assignment_accessMB(
                assignment=assignment,
                student_id=student_id,
            )

            if assignment.status != "published":
                raise AssignmentNotAvailableErrorMB(
                    "Only published assignments accept submissions"
                )

            submitted_at = datetime.now(
                timezone.utc
            )

            is_late = self.validate_submission_deadlineMB(
                assignment=assignment,
                submitted_at=submitted_at,
            )

            attempts_count = (
                self.submission_repository.get_submission_attempt_countMB(
                    assignment_id=assignment.id,
                    student_id=student_id,
                )
            )

            if (
                attempts_count > 0
                and not assignment.allow_resubmission
            ):
                raise InvalidSubmissionErrorMB(
                    "Resubmission is not allowed for this assignment"
                )

            if attempts_count >= assignment.max_attempts:
                raise SubmissionLimitExceededErrorMB(
                    "Maximum submission attempts have been reached"
                )

            self.validate_file_ownershipMB(
                file_ids=submission_data.file_ids,
                student_id=student_id,
            )

            if (
                not submission_data.text_answer
                and not submission_data.file_ids
            ):
                raise InvalidSubmissionErrorMB(
                    "A submission must contain text or at least one file"
                )

            submission = (
                self.submission_repository.create_submissionMB({
                    "assignment_id": assignment.id,
                    "student_id": student_id,
                    "attempt_number": attempts_count + 1,
                    "text_answer": submission_data.text_answer,
                    "submitted_at": submitted_at,
                    "is_late": is_late,
                    "status": "submitted",
                })
            )

            self.create_submission_file_recordsMB(
                submission_id=submission.id,
                file_ids=submission_data.file_ids,
            )

            notification_event_service = (
                LMSNotificationEventServiceMB(self.db)
            )

            notification_events = [
                notification_event_service.create_user_eventMB(
                    user_id=student_id,
                    title="Assignment submission received",
                    message=(
                        f"Your submission for {assignment.title} "
                        "has been received successfully."
                    ),
                    notification_type="submission_confirmation",
                    related_resource_type="submission",
                    related_resource_id=submission.id,
                    event_key=f"submission:{submission.id}:received",
                )
            ]

            self.db.commit()

            notification_event_service.send_created_notification_emailsMB(
                notification_events
            )

            return self.get_submissionMB(
                submission.id
            )

        except IntegrityError:

            self.db.rollback()

            raise SubmissionLimitExceededErrorMB(
                "The submission conflicts with an existing attempt"
            )

        except Exception:

            self.db.rollback()
            raise

    def get_student_submissionsMB(
        self,
        assignment_id: int,
        student_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError(
                "Invalid pagination values"
            )

        assignment = self.assignment_service.get_assignmentMB(
            assignment_id
        )

        enrollment = (
            self.assignment_service.enrollment_repository.get_active_enrollmentMB(
                student_id=student_id,
                course_id=assignment.course_id,
            )
        )

        if not enrollment:
            raise ResourceAccessDeniedErrorMB(
                "Active enrollment is required to view submissions"
            )

        items, total = (
            self.submission_repository.get_student_assignment_submissionsMB(
                assignment_id=assignment_id,
                student_id=student_id,
                page=page,
                page_size=page_size,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_assignment_submissionsMB(
        self,
        assignment_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError(
                "Invalid pagination values"
            )

        assignment = self.assignment_service.get_assignmentMB(
            assignment_id
        )

        self.require_submission_read_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
        )

        items, total = (
            self.submission_repository.get_assignment_submissionsMB(
                assignment_id=assignment_id,
                page=page,
                page_size=page_size,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_submission_detailsMB(
        self,
        submission_id: int,
        requesting_user_id: int,
    ):

        submission = self.get_submissionMB(
            submission_id
        )

        if submission.student_id == requesting_user_id:
            return submission

        assignment = self.assignment_service.get_assignmentMB(
            submission.assignment_id
        )

        self.require_submission_read_permissionMB(
            user_id=requesting_user_id,
            course_id=assignment.course_id,
        )

        return submission

    def update_submissionMB(
        self,
        submission_id: int,
        update_data: SubmissionUpdateSchemaMB,
        requesting_user_id: int,
    ):

        try:

            submission = self.get_submissionMB(
                submission_id
            )

            self.validate_submission_ownershipMB(
                submission=submission,
                student_id=requesting_user_id,
            )

            assignment = self.get_assignment_for_submissionMB(
                submission.assignment_id
            )

            self.assignment_service.validate_assignment_accessMB(
                assignment=assignment,
                student_id=requesting_user_id,
            )

            if assignment.status != "published":
                raise AssignmentNotAvailableErrorMB(
                    "This assignment is not accepting submission updates"
                )

            if not assignment.allow_resubmission:
                raise InvalidSubmissionErrorMB(
                    "Submission updates are disabled for this assignment"
                )

            if submission.status != "submitted":
                raise InvalidSubmissionErrorMB(
                    "Submissions under review or already graded cannot be changed"
                )

            if submission.attempt_number > assignment.max_attempts:
                raise SubmissionLimitExceededErrorMB(
                    "The submission exceeds the assignment attempt limit"
                )

            changes = update_data.model_dump(
                exclude_unset=True
            )

            submitted_at = datetime.now(
                timezone.utc
            )

            is_late = self.validate_submission_deadlineMB(
                assignment=assignment,
                submitted_at=submitted_at,
            )

            new_file_ids = changes.pop(
                "file_ids",
                None,
            )

            if new_file_ids is not None:

                self.validate_file_ownershipMB(
                    file_ids=new_file_ids,
                    student_id=requesting_user_id,
                )

                existing_files = (
                    self.submission_file_repository.get_submission_filesMB(
                        submission.id
                    )
                )

                for submission_file in existing_files:

                    self.submission_file_repository.delete_submission_fileMB(
                        submission_file
                    )

                self.create_submission_file_recordsMB(
                    submission_id=submission.id,
                    file_ids=new_file_ids,
                )

            final_text_answer = changes.get(
                "text_answer",
                submission.text_answer,
            )

            if new_file_ids is None:

                has_files = bool(
                    self.submission_file_repository.get_submission_filesMB(
                        submission.id
                    )
                )

            else:

                has_files = bool(new_file_ids)

            if not final_text_answer and not has_files:
                raise InvalidSubmissionErrorMB(
                    "A submission must contain text or at least one file"
                )

            changes["submitted_at"] = submitted_at
            changes["is_late"] = is_late

            submission = (
                self.submission_repository.update_submissionMB(
                    submission=submission,
                    update_data=changes,
                )
            )

            self.db.commit()

            return self.get_submissionMB(
                submission.id
            )

        except Exception:

            self.db.rollback()
            raise

    def get_submission_attemptsMB(
        self,
        submission_id: int,
        requesting_user_id: int,
    ):

        submission = self.get_submissionMB(
            submission_id
        )

        assignment = self.assignment_service.get_assignmentMB(
            submission.assignment_id
        )

        if submission.student_id != requesting_user_id:

            self.require_submission_read_permissionMB(
                user_id=requesting_user_id,
                course_id=assignment.course_id,
            )

        items, total = (
            self.submission_repository.get_student_assignment_submissionsMB(
                assignment_id=submission.assignment_id,
                student_id=submission.student_id,
                page=1,
                page_size=assignment.max_attempts,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": 1,
            "page_size": assignment.max_attempts,
            "pages": 1 if total else 0,
        }

    def get_submission_file_for_downloadMB(
        self,
        submission_id: int,
        file_id: int,
        requesting_user_id: int,
    ):

        submission = self.get_submissionMB(
            submission_id
        )

        submission_files = (
            self.submission_file_repository.get_submission_filesMB(
                submission_id
            )
        )

        file_is_attached = any(
            submission_file.file_id == file_id
            for submission_file in submission_files
        )

        if not file_is_attached:
            raise FileNotFoundErrorMB(
                "File is not attached to this submission"
            )

        if submission.student_id != requesting_user_id:

            assignment = self.assignment_service.get_assignmentMB(
                submission.assignment_id
            )

            self.require_submission_read_permissionMB(
                user_id=requesting_user_id,
                course_id=assignment.course_id,
            )

        stored_file = self.file_service.get_fileMB(
            file_id
        )

        try:

            file_path = self.file_service.storage_service.get_file_pathMB(
                stored_file.storage_path
            )

        except FileNotFoundError:

            raise FileNotFoundErrorMB(
                "Stored submission file was not found"
            )

        return stored_file, file_path