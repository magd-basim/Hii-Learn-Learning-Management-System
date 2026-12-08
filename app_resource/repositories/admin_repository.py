from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app_resource.models.user import UserModelMB
from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB


class AdminRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def count_usersMB(self, active_only: bool = False) -> int:
        statement = select(func.count(UserModelMB.id))

        if active_only:
            statement = statement.where(
                UserModelMB.is_active.is_(True)
            )

        return self.db.scalar(statement) or 0

    def count_coursesMB(self, published_only: bool = False) -> int:
        statement = select(func.count(CourseModelMB.id))

        if published_only:
            statement = statement.where(
                CourseModelMB.status == "published"
            )

        return self.db.scalar(statement) or 0

    def count_enrollmentsMB(
        self,
        status: str | None = None,
    ) -> int:
        statement = select(func.count(EnrollmentModelMB.id))

        if status:
            statement = statement.where(
                EnrollmentModelMB.status == status
            )

        return self.db.scalar(statement) or 0

    def get_usersMB(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        is_active: bool | None = None,
    ):
        statement = select(UserModelMB)

        if search:
            search_pattern = f"%{search.strip()}%"

            statement = statement.where(
                or_(
                    UserModelMB.username.ilike(search_pattern),
                    UserModelMB.email.ilike(search_pattern),
                    UserModelMB.first_name.ilike(search_pattern),
                    UserModelMB.last_name.ilike(search_pattern),
                )
            )

        if is_active is not None:
            statement = statement.where(
                UserModelMB.is_active.is_(is_active)
            )

        count_statement = select(
            func.count()
        ).select_from(
            statement.order_by(None).subquery()
        )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            UserModelMB.created_at.desc(),
            UserModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def get_coursesMB(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        status: str | None = None,
    ):
        statement = select(CourseModelMB)

        if search:
            search_pattern = f"%{search.strip()}%"

            statement = statement.where(
                or_(
                    CourseModelMB.title.ilike(search_pattern),
                    CourseModelMB.description.ilike(search_pattern),
                    CourseModelMB.short_description.ilike(
                        search_pattern
                    ),
                )
            )

        if status:
            statement = statement.where(
                CourseModelMB.status == status
            )

        count_statement = select(
            func.count()
        ).select_from(
            statement.order_by(None).subquery()
        )

        total = self.db.scalar(count_statement) or 0

        statement = statement.order_by(
            CourseModelMB.created_at.desc(),
            CourseModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(page_size)

        items = list(self.db.scalars(statement).all())

        return items, total

    def get_enrollmentsMB(
        self,
        page: int = 1,
        page_size: int = 20,
        course_id: int | None = None,
        student_id: int | None = None,
        status: str | None = None,
    ):
        statement = select(EnrollmentModelMB)

        if course_id is not None:
            statement = statement.where(
                EnrollmentModelMB.course_id == course_id
            )

        if student_id is not None:
            statement = statement.where(
                EnrollmentModelMB.student_id == student_id
            )

        if status:
            statement = statement.where(
                EnrollmentModelMB.status == status
            )

        count_statement = select(
            func.count()
        ).select_from(
            statement.order_by(None).subquery()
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

    def get_recent_usersMB(self, limit: int = 5):
        statement = (
            select(UserModelMB)
            .order_by(
                UserModelMB.created_at.desc(),
                UserModelMB.id.desc(),
            )
            .limit(limit)
        )

        return list(self.db.scalars(statement).all())

    def get_recent_coursesMB(self, limit: int = 5):
        statement = (
            select(CourseModelMB)
            .order_by(
                CourseModelMB.created_at.desc(),
                CourseModelMB.id.desc(),
            )
            .limit(limit)
        )

        return list(self.db.scalars(statement).all())

    def get_recent_enrollmentsMB(self, limit: int = 5):
        statement = (
            select(EnrollmentModelMB)
            .order_by(
                EnrollmentModelMB.enrolled_at.desc(),
                EnrollmentModelMB.id.desc(),
            )
            .limit(limit)
        )

        return list(self.db.scalars(statement).all())
