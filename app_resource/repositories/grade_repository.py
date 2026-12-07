
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.grade import GradeModelMB
from app_resource.models.submission import SubmissionModelMB


class GradeRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_gradeMB(
        self,
        grade_data: dict,
    ):

        grade = GradeModelMB(
            **grade_data
        )

        self.db.add(grade)
        self.db.flush()
        self.db.refresh(grade)

        return grade

    def get_grade_by_idMB(
        self,
        grade_id: int,
    ):

        statement = select(
            GradeModelMB
        ).where(
            GradeModelMB.id == grade_id
        )

        return self.db.scalar(statement)

    def get_grade_by_submissionMB(
        self,
        submission_id: int,
    ):

        statement = select(
            GradeModelMB
        ).where(
            GradeModelMB.submission_id == submission_id
        )

        return self.db.scalar(statement)

    def update_gradeMB(
        self,
        grade: GradeModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(
                grade,
                field,
                value,
            )

        self.db.flush()
        self.db.refresh(grade)

        return grade

    def get_student_course_gradesMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = (
            select(GradeModelMB)
            .join(
                SubmissionModelMB,
                SubmissionModelMB.id == GradeModelMB.submission_id,
            )
            .join(
                AssignmentModelMB,
                AssignmentModelMB.id == SubmissionModelMB.assignment_id,
            )
            .where(
                SubmissionModelMB.student_id == student_id,
                AssignmentModelMB.course_id == course_id,
            )
            .order_by(
                GradeModelMB.graded_at.desc(),
                GradeModelMB.id.desc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_course_gradesMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        statement = (
            select(GradeModelMB)
            .join(
                SubmissionModelMB,
                SubmissionModelMB.id == GradeModelMB.submission_id,
            )
            .join(
                AssignmentModelMB,
                AssignmentModelMB.id == SubmissionModelMB.assignment_id,
            )
            .where(
                AssignmentModelMB.course_id == course_id
            )
        )

        count_statement = (
            select(func.count(GradeModelMB.id))
            .join(
                SubmissionModelMB,
                SubmissionModelMB.id == GradeModelMB.submission_id,
            )
            .join(
                AssignmentModelMB,
                AssignmentModelMB.id == SubmissionModelMB.assignment_id,
            )
            .where(
                AssignmentModelMB.course_id == course_id
            )
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = statement.order_by(
            GradeModelMB.graded_at.desc(),
            GradeModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(
            page_size
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def get_student_grade_summaryMB(
        self,
        student_id: int,
        course_id: int,
    ):

        grades = self.get_student_course_gradesMB(
            student_id=student_id,
            course_id=course_id,
        )

        average_score = None

        if grades:

            average_score = (
                sum(
                    (grade.score for grade in grades),
                    start=0,
                )
                / len(grades)
            )

        total_submissions_statement = (
            select(func.count(SubmissionModelMB.id))
            .join(
                AssignmentModelMB,
                AssignmentModelMB.id == SubmissionModelMB.assignment_id,
            )
            .where(
                SubmissionModelMB.student_id == student_id,
                AssignmentModelMB.course_id == course_id,
            )
        )

        total_submissions = self.db.scalar(
            total_submissions_statement
        ) or 0

        return {
            "course_id": course_id,
            "total_submissions": total_submissions,
            "graded_submissions": len(grades),
            "average_score": average_score,
            "grades": grades,
        }
