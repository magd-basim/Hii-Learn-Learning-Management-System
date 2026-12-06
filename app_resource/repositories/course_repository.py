
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app_resource.models.course import CourseModelMB


class CourseRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_courseMB(self, course_data: dict):

        course = CourseModelMB(**course_data)

        self.db.add(course)
        self.db.flush()
        self.db.refresh(course)

        return course

    def get_course_by_idMB(self, course_id: int):

        statement = select(CourseModelMB).where(
            CourseModelMB.id == course_id
        )

        return self.db.scalar(statement)

    def get_course_by_slugMB(self, slug: str):

        statement = select(CourseModelMB).where(
            CourseModelMB.slug == slug
        )

        return self.db.scalar(statement)

    def slug_existsMB(
        self,
        slug: str,
        exclude_course_id: int | None = None,
    ) -> bool:

        statement = select(CourseModelMB.id).where(
            CourseModelMB.slug == slug
        )

        if exclude_course_id is not None:
            statement = statement.where(
                CourseModelMB.id != exclude_course_id
            )

        return self.db.scalar(statement) is not None

    def get_coursesMB(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        visibility: str | None = None,
        level: str | None = None,
        search: str | None = None,
        created_by: int | None = None,
        published_only: bool = False,
    ):

        statement = select(CourseModelMB)

        if status:
            statement = statement.where(
                CourseModelMB.status == status
            )

        if visibility:
            statement = statement.where(
                CourseModelMB.visibility == visibility
            )

        if level:
            statement = statement.where(
                CourseModelMB.level == level
            )

        if created_by is not None:
            statement = statement.where(
                CourseModelMB.created_by == created_by
            )

        if published_only:
            statement = statement.where(
                CourseModelMB.status == "published",
                CourseModelMB.visibility.in_(
                    ["public", "unlisted"]
                ),
            )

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

        items = list(
            self.db.scalars(statement).all()
        )

        return items, total

    def get_courses_by_creatorMB(
        self,
        created_by: int,
        page: int = 1,
        page_size: int = 20,
    ):

        return self.get_coursesMB(
            page=page,
            page_size=page_size,
            created_by=created_by,
        )

    def update_courseMB(
        self,
        course: CourseModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(course, field, value)

        self.db.flush()
        self.db.refresh(course)

        return course

    def update_course_statusMB(
        self,
        course: CourseModelMB,
        status: str,
        published_at=None,
    ):

        course.status = status
        course.published_at = published_at

        self.db.flush()
        self.db.refresh(course)

        return course

    def delete_courseMB(self, course: CourseModelMB):

        self.db.delete(course)
        self.db.flush()

    def get_published_coursesMB(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        level: str | None = None,
    ):

        return self.get_coursesMB(
            page=page,
            page_size=page_size,
            status="published",
            visibility="public",
            level=level,
            search=search,
            published_only=True,
        )
