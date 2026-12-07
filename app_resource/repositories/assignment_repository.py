
from sqlalchemy import func, inspect, select, text
from sqlalchemy.orm import Session

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)


class AssignmentRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_assignmentMB(
        self,
        assignment_data: dict,
    ):

        assignment = AssignmentModelMB(
            **assignment_data
        )

        self.db.add(assignment)
        self.db.flush()
        self.db.refresh(assignment)

        return assignment

    def get_assignment_by_idMB(
        self,
        assignment_id: int,
    ):

        statement = select(
            AssignmentModelMB
        ).where(
            AssignmentModelMB.id == assignment_id
        )

        return self.db.scalar(statement)

    def get_assignment_for_updateMB(
        self,
        assignment_id: int,
    ):

        statement = (
            select(AssignmentModelMB)
            .where(
                AssignmentModelMB.id == assignment_id
            )
            .with_for_update()
        )

        return self.db.scalar(statement)

    def get_assignments_by_courseMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
        published_only: bool = False,
    ):

        statement = select(
            AssignmentModelMB
        ).where(
            AssignmentModelMB.course_id == course_id
        )

        count_statement = select(
            func.count(AssignmentModelMB.id)
        ).where(
            AssignmentModelMB.course_id == course_id
        )

        if published_only:

            statement = statement.where(
                AssignmentModelMB.status == "published"
            )

            count_statement = count_statement.where(
                AssignmentModelMB.status == "published"
            )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = statement.order_by(
            AssignmentModelMB.created_at.desc(),
            AssignmentModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(
            page_size
        )

        items = list(
            self.db.scalars(statement).all()
        )

        return items, total

    def get_assignments_by_lessonMB(
        self,
        lesson_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        statement = select(
            AssignmentModelMB
        ).where(
            AssignmentModelMB.lesson_id == lesson_id
        )

        count_statement = select(
            func.count(AssignmentModelMB.id)
        ).where(
            AssignmentModelMB.lesson_id == lesson_id
        )

        total = self.db.scalar(
            count_statement
        ) or 0

        statement = statement.order_by(
            AssignmentModelMB.created_at.desc(),
            AssignmentModelMB.id.desc(),
        ).offset(
            (page - 1) * page_size
        ).limit(
            page_size
        )

        return list(
            self.db.scalars(statement).all()
        ), total

    def update_assignmentMB(
        self,
        assignment: AssignmentModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(
                assignment,
                field,
                value,
            )

        self.db.flush()
        self.db.refresh(assignment)

        return assignment

    def delete_assignmentMB(
        self,
        assignment: AssignmentModelMB,
    ):

        self.db.delete(assignment)
        self.db.flush()

    def update_assignment_statusMB(
        self,
        assignment: AssignmentModelMB,
        new_status: str,
    ):

        assignment.status = new_status

        self.db.flush()
        self.db.refresh(assignment)

        return assignment

    def get_published_assignmentsMB(
        self,
        course_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        return self.get_assignments_by_courseMB(
            course_id=course_id,
            page=page,
            page_size=page_size,
            published_only=True,
        )

    def lesson_belongs_to_courseMB(
        self,
        lesson_id: int,
        course_id: int,
    ) -> bool:

        statement = (
            select(LessonModelMB.id)
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id
                == LessonModelMB.section_id,
            )
            .where(
                LessonModelMB.id == lesson_id,
                CourseSectionModelMB.course_id == course_id,
            )
        )

        return self.db.scalar(statement) is not None

    def has_submissionsMB(
        self,
        assignment_id: int,
    ) -> bool:

        if not inspect(
            self.db.get_bind()
        ).has_table("submissions"):

            return False

        result = self.db.execute(
            text(
                "SELECT EXISTS "
                "(SELECT 1 FROM submissions "
                "WHERE assignment_id = :assignment_id)"
            ),
            {
                "assignment_id": assignment_id,
            },
        )

        return bool(result.scalar())
