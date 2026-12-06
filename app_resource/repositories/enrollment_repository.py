
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.user import UserModelMB


class EnrollmentRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_enrollmentMB(self, enrollment_data: dict):

        enrollment = EnrollmentModelMB(**enrollment_data)

        self.db.add(enrollment)
        self.db.flush()
        self.db.refresh(enrollment)

        return enrollment

    def get_enrollment_by_idMB(self, enrollment_id: int):

        statement = select(
            EnrollmentModelMB
        ).where(
            EnrollmentModelMB.id == enrollment_id
        )

        return self.db.scalar(statement)

    def get_student_course_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = select(
            EnrollmentModelMB
        ).where(
            EnrollmentModelMB.student_id == student_id,
            EnrollmentModelMB.course_id == course_id,
        )

        return self.db.scalar(statement)

    def check_existing_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ) -> bool:

        statement = select(
            EnrollmentModelMB.id
        ).where(
            EnrollmentModelMB.student_id == student_id,
            EnrollmentModelMB.course_id == course_id,
        )

        return self.db.scalar(statement) is not None

    def get_active_enrollmentMB(
        self,
        student_id: int,
        course_id: int,
    ):

        statement = select(
            EnrollmentModelMB
        ).where(
            EnrollmentModelMB.student_id == student_id,
            EnrollmentModelMB.course_id == course_id,
            EnrollmentModelMB.status == "active",
        )

        return self.db.scalar(statement)

    def get_student_enrollmentsMB(
        self,
        student_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
    ):

        statement = select(
            EnrollmentModelMB
        ).where(
            EnrollmentModelMB.student_id == student_id
        )

        count_statement = select(
            func.count(EnrollmentModelMB.id)
        ).where(
            EnrollmentModelMB.student_id == student_id
        )

        if status:

            statement = statement.where(
                EnrollmentModelMB.status == status
            )

            count_statement = count_statement.where(
                EnrollmentModelMB.status == status
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            EnrollmentModelMB.enrolled_at.desc(),
            EnrollmentModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def get_course_enrollmentsMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
    ):

        statement = (
            select(EnrollmentModelMB)
            .where(
                EnrollmentModelMB.course_id == course_id
            )
        )

        count_statement = select(
            func.count(EnrollmentModelMB.id)
        ).where(
            EnrollmentModelMB.course_id == course_id
        )

        if status:

            statement = statement.where(
                EnrollmentModelMB.status == status
            )

            count_statement = count_statement.where(
                EnrollmentModelMB.status == status
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            EnrollmentModelMB.enrolled_at.desc(),
            EnrollmentModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def get_course_studentsMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
        status: str | None = "active",
    ):

        statement = (
            select(
                EnrollmentModelMB,
                UserModelMB,
            )
            .join(
                UserModelMB,
                UserModelMB.id == EnrollmentModelMB.student_id,
            )
            .where(
                EnrollmentModelMB.course_id == course_id
            )
        )

        count_statement = (
            select(func.count(EnrollmentModelMB.id))
            .join(
                UserModelMB,
                UserModelMB.id == EnrollmentModelMB.student_id,
            )
            .where(
                EnrollmentModelMB.course_id == course_id
            )
        )

        if status:

            statement = statement.where(
                EnrollmentModelMB.status == status
            )

            count_statement = count_statement.where(
                EnrollmentModelMB.status == status
            )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            EnrollmentModelMB.enrolled_at.desc()
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        return list(self.db.execute(statement).all()), total

    def update_enrollment_statusMB(
        self,
        enrollment: EnrollmentModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(enrollment, field, value)

        self.db.flush()
        self.db.refresh(enrollment)

        return enrollment

    def count_course_enrollmentsMB(
        self,
        course_id: int,
        status: str | None = None,
    ) -> int:

        statement = select(
            func.count(EnrollmentModelMB.id)
        ).where(
            EnrollmentModelMB.course_id == course_id
        )

        if status:
            statement = statement.where(
                EnrollmentModelMB.status == status
            )

        return self.db.scalar(statement) or 0

    def get_course_with_enrollmentsMB(
        self,
        course_id: int,
    ):

        statement = select(
            CourseModelMB
        ).where(
            CourseModelMB.id == course_id
        )

        return self.db.scalar(statement)
