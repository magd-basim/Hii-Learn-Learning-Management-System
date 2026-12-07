
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app_resource.models.submission import (
    SubmissionFileModelMB,
    SubmissionModelMB,
)


class SubmissionRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_submissionMB(
        self,
        submission_data: dict,
    ):

        submission = SubmissionModelMB(
            **submission_data
        )

        self.db.add(submission)
        self.db.flush()
        self.db.refresh(submission)

        return submission

    def get_submission_by_idMB(
        self,
        submission_id: int,
    ):

        statement = (
            select(SubmissionModelMB)
            .options(
                selectinload(
                    SubmissionModelMB.submission_files
                )
            )
            .where(
                SubmissionModelMB.id == submission_id
            )
        )

        return self.db.scalar(statement)

    def get_student_assignment_submissionsMB(
        self,
        assignment_id: int,
        student_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        statement = (
            select(SubmissionModelMB)
            .options(
                selectinload(
                    SubmissionModelMB.submission_files
                )
            )
            .where(
                SubmissionModelMB.assignment_id == assignment_id,
                SubmissionModelMB.student_id == student_id,
            )
        )

        count_statement = select(
            func.count(SubmissionModelMB.id)
        ).where(
            SubmissionModelMB.assignment_id == assignment_id,
            SubmissionModelMB.student_id == student_id,
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = statement.order_by(
            SubmissionModelMB.attempt_number.desc()
        ).offset(
            (page - 1) * page_size
        ).limit(
            page_size
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def get_assignment_submissionsMB(
        self,
        assignment_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        statement = (
            select(SubmissionModelMB)
            .options(
                selectinload(
                    SubmissionModelMB.submission_files
                )
            )
            .where(
                SubmissionModelMB.assignment_id == assignment_id
            )
        )

        count_statement = select(
            func.count(SubmissionModelMB.id)
        ).where(
            SubmissionModelMB.assignment_id == assignment_id
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = statement.order_by(
            SubmissionModelMB.submitted_at.desc(),
            SubmissionModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(
            page_size
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def get_submission_attempt_countMB(
        self,
        assignment_id: int,
        student_id: int,
    ) -> int:

        statement = select(
            func.count(SubmissionModelMB.id)
        ).where(
            SubmissionModelMB.assignment_id == assignment_id,
            SubmissionModelMB.student_id == student_id,
        )

        return self.db.scalar(statement) or 0

    def update_submissionMB(
        self,
        submission: SubmissionModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(
                submission,
                field,
                value,
            )

        self.db.flush()
        self.db.refresh(submission)

        return submission

    def update_submission_statusMB(
        self,
        submission: SubmissionModelMB,
        new_status: str,
    ):

        submission.status = new_status

        self.db.flush()
        self.db.refresh(submission)

        return submission

    def get_latest_submissionMB(
        self,
        assignment_id: int,
        student_id: int,
    ):

        statement = (
            select(SubmissionModelMB)
            .options(
                selectinload(
                    SubmissionModelMB.submission_files
                )
            )
            .where(
                SubmissionModelMB.assignment_id == assignment_id,
                SubmissionModelMB.student_id == student_id,
            )
            .order_by(
                SubmissionModelMB.attempt_number.desc()
            )
            .limit(1)
        )

        return self.db.scalar(statement)


class SubmissionFileRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_submission_fileMB(
        self,
        submission_file_data: dict,
    ):

        submission_file = SubmissionFileModelMB(
            **submission_file_data
        )

        self.db.add(submission_file)
        self.db.flush()
        self.db.refresh(submission_file)

        return submission_file

    def get_submission_filesMB(
        self,
        submission_id: int,
    ):

        statement = select(
            SubmissionFileModelMB
        ).where(
            SubmissionFileModelMB.submission_id == submission_id
        ).order_by(
            SubmissionFileModelMB.created_at.asc()
        )

        return list(
            self.db.scalars(statement).all()
        )

    def delete_submission_fileMB(
        self,
        submission_file: SubmissionFileModelMB,
    ):

        self.db.delete(submission_file)
        self.db.flush()
