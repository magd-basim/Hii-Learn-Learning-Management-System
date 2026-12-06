
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonMaterialModelMB,
    LessonModelMB,
)


class CourseSectionRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_course_sectionMB(self, section_data: dict):

        section = CourseSectionModelMB(**section_data)

        self.db.add(section)
        self.db.flush()
        self.db.refresh(section)

        return section

    def get_section_by_idMB(self, section_id: int):

        statement = select(
            CourseSectionModelMB
        ).where(
            CourseSectionModelMB.id == section_id
        )

        return self.db.scalar(statement)

    def get_sections_by_courseMB(
        self,
        course_id: int,
        published_only: bool = False,
    ):

        statement = select(
            CourseSectionModelMB
        ).where(
            CourseSectionModelMB.course_id == course_id
        )

        if published_only:
            statement = statement.where(
                CourseSectionModelMB.is_published.is_(True)
            )

        statement = statement.order_by(
            CourseSectionModelMB.position,
            CourseSectionModelMB.id,
        )

        return list(self.db.scalars(statement).all())

    def get_next_section_positionMB(self, course_id: int) -> int:

        statement = select(
            func.max(CourseSectionModelMB.position)
        ).where(
            CourseSectionModelMB.course_id == course_id
        )

        current_position = self.db.scalar(statement)

        return (current_position or 0) + 1

    def update_course_sectionMB(
        self,
        section: CourseSectionModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(section, field, value)

        self.db.flush()
        self.db.refresh(section)

        return section

    def delete_course_sectionMB(
        self,
        section: CourseSectionModelMB,
    ):

        self.db.delete(section)
        self.db.flush()

    def update_section_positionMB(
        self,
        section: CourseSectionModelMB,
        position: int,
    ):

        section.position = position
        self.db.flush()

        return section

    def get_sections_countMB(self, course_id: int) -> int:

        statement = select(
            func.count(CourseSectionModelMB.id)
        ).where(
            CourseSectionModelMB.course_id == course_id
        )

        return self.db.scalar(statement) or 0


class LessonRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_lessonMB(self, lesson_data: dict):

        lesson = LessonModelMB(**lesson_data)

        self.db.add(lesson)
        self.db.flush()
        self.db.refresh(lesson)

        return lesson

    def get_lesson_by_idMB(self, lesson_id: int):

        statement = select(
            LessonModelMB
        ).where(
            LessonModelMB.id == lesson_id
        )

        return self.db.scalar(statement)

    def get_lessons_by_sectionMB(
        self,
        section_id: int,
        published_only: bool = False,
    ):

        statement = select(
            LessonModelMB
        ).where(
            LessonModelMB.section_id == section_id
        )

        if published_only:
            statement = statement.where(
                LessonModelMB.is_published.is_(True)
            )

        statement = statement.order_by(
            LessonModelMB.position,
            LessonModelMB.id,
        )

        return list(self.db.scalars(statement).all())

    def get_lessons_by_courseMB(
        self,
        course_id: int,
        published_only: bool = False,
    ):

        statement = (
            select(LessonModelMB)
            .join(
                CourseSectionModelMB,
                CourseSectionModelMB.id == LessonModelMB.section_id,
            )
            .where(
                CourseSectionModelMB.course_id == course_id
            )
        )

        if published_only:
            statement = statement.where(
                CourseSectionModelMB.is_published.is_(True),
                LessonModelMB.is_published.is_(True),
            )

        statement = statement.order_by(
            CourseSectionModelMB.position,
            LessonModelMB.position,
        )

        return list(self.db.scalars(statement).all())

    def get_next_lesson_positionMB(self, section_id: int) -> int:

        statement = select(
            func.max(LessonModelMB.position)
        ).where(
            LessonModelMB.section_id == section_id
        )

        current_position = self.db.scalar(statement)

        return (current_position or 0) + 1

    def update_lessonMB(
        self,
        lesson: LessonModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(lesson, field, value)

        self.db.flush()
        self.db.refresh(lesson)

        return lesson

    def delete_lessonMB(self, lesson: LessonModelMB):

        self.db.delete(lesson)
        self.db.flush()

    def update_lesson_positionMB(
        self,
        lesson: LessonModelMB,
        position: int,
    ):

        lesson.position = position
        self.db.flush()

        return lesson

    def get_published_lessonsMB(self, section_id: int):

        return self.get_lessons_by_sectionMB(
            section_id=section_id,
            published_only=True,
        )

    def get_lessons_countMB(self, section_id: int) -> int:

        statement = select(
            func.count(LessonModelMB.id)
        ).where(
            LessonModelMB.section_id == section_id
        )

        return self.db.scalar(statement) or 0


class LessonMaterialRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_lesson_materialMB(self, material_data: dict):

        material = LessonMaterialModelMB(**material_data)

        self.db.add(material)
        self.db.flush()
        self.db.refresh(material)

        return material

    def get_material_by_idMB(self, material_id: int):

        statement = select(
            LessonMaterialModelMB
        ).where(
            LessonMaterialModelMB.id == material_id
        )

        return self.db.scalar(statement)

    def get_materials_by_lessonMB(self, lesson_id: int):

        statement = select(
            LessonMaterialModelMB
        ).where(
            LessonMaterialModelMB.lesson_id == lesson_id
        ).order_by(
            LessonMaterialModelMB.created_at,
            LessonMaterialModelMB.id,
        )

        return list(self.db.scalars(statement).all())

    def delete_lesson_materialMB(
        self,
        material: LessonMaterialModelMB,
    ):

        self.db.delete(material)
        self.db.flush()

    def get_materials_countMB(self, lesson_id: int) -> int:

        statement = select(
            func.count(LessonMaterialModelMB.id)
        ).where(
            LessonMaterialModelMB.lesson_id == lesson_id
        )

        return self.db.scalar(statement) or 0
