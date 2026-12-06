
import re
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.user_role import UserRoleModelMB
from app_resource.repositories.course_content_repository import (
    CourseSectionRepositoryMB,
    LessonMaterialRepositoryMB,
    LessonRepositoryMB,
)
from app_resource.repositories.course_repository import CourseRepositoryMB
from app_resource.repositories.stored_file_repository import (
    StoredFileRepositoryMB,
)
from app_resource.schemas.course_content import (
    CourseSectionCreateSchemaMB,
    CourseSectionUpdateSchemaMB,
    ContentReorderSchemaMB,
    LessonCreateSchemaMB,
    LessonMaterialCreateSchemaMB,
    LessonUpdateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


class CourseContentBaseServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.course_repository = CourseRepositoryMB(db)
        self.section_repository = CourseSectionRepositoryMB(db)
        self.lesson_repository = LessonRepositoryMB(db)
        self.material_repository = LessonMaterialRepositoryMB(db)
        self.file_repository = StoredFileRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

    def get_courseMB(self, course_id: int):

        course = self.course_repository.get_course_by_idMB(course_id)

        if not course:
            raise UserNotFoundErrorMB("Course not found")

        return course

    def get_sectionMB(self, section_id: int):

        section = self.section_repository.get_section_by_idMB(
            section_id
        )

        if not section:
            raise UserNotFoundErrorMB("Course section not found")

        return section

    def get_lessonMB(self, lesson_id: int):

        lesson = self.lesson_repository.get_lesson_by_idMB(
            lesson_id
        )

        if not lesson:
            raise UserNotFoundErrorMB("Lesson not found")

        return lesson

    def get_materialMB(self, material_id: int):

        material = self.material_repository.get_material_by_idMB(
            material_id
        )

        if not material:
            raise UserNotFoundErrorMB("Lesson material not found")

        return material

    def get_course_for_sectionMB(self, section: CourseSectionModelMB):

        return self.get_courseMB(section.course_id)

    def get_course_for_lessonMB(self, lesson: LessonModelMB):

        section = self.get_sectionMB(lesson.section_id)

        return self.get_course_for_sectionMB(section)

    def check_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ) -> bool:

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

    def require_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ):

        if not self.check_course_permissionMB(
            user_id,
            course_id,
            permission_code,
        ):
            raise PermissionDeniedErrorMB(
                "You do not have permission to manage this course"
            )

    def user_has_course_student_roleMB(
        self,
        user_id: int,
        course_id: int,
    ) -> bool:

        return self.authorization_service.check_user_roleMB(
            user_id=user_id,
            role_code="student",
            scope_type="course",
            scope_id=course_id,
        )

    def validate_lesson_accessMB(
        self,
        lesson: LessonModelMB,
        user_id: int | None,
    ):

        section = self.get_sectionMB(lesson.section_id)
        course = self.get_course_for_sectionMB(section)

        if (
            course.status != "published"
            or not section.is_published
            or not lesson.is_published
        ):
            raise ResourceAccessDeniedErrorMB(
                "This lesson is not available"
            )

        if user_id is None:

            if (
                lesson.is_preview
                and course.visibility in ("public", "unlisted")
            ):
                return True

            raise PermissionDeniedErrorMB(
                "Authentication is required to access this lesson"
            )

        if self.check_course_permissionMB(
            user_id,
            course.id,
            "course.update",
        ):
            return True

        if (
            lesson.is_preview
            and course.visibility in ("public", "unlisted")
        ):
            return True

        if self.user_has_course_student_roleMB(
            user_id,
            course.id,
        ):
            return True

        raise PermissionDeniedErrorMB(
            "You do not have access to this course lesson"
        )

    def commit_transactionMB(self):

        try:
            self.db.commit()

        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "The requested content conflicts with existing data"
            )

        except Exception:
            self.db.rollback()
            raise


class CourseSectionServiceMB(CourseContentBaseServiceMB):

    def create_course_sectionMB(
        self,
        course_id: int,
        section_data: CourseSectionCreateSchemaMB,
        user_id: int,
    ):

        course = self.get_courseMB(course_id)

        if course.status == "archived":
            raise ValueError(
                "Cannot add sections to an archived course"
            )

        self.require_course_permissionMB(
            user_id,
            course_id,
            "course.update",
        )

        try:

            position = (
                self.section_repository.get_next_section_positionMB(
                    course_id
                )
            )

            section = self.section_repository.create_course_sectionMB({
                "course_id": course_id,
                "title": section_data.title,
                "description": section_data.description,
                "position": position,
                "is_published": False,
            })

            self.commit_transactionMB()

            return section

        except Exception:
            self.db.rollback()
            raise

    def get_course_sectionsMB(
        self,
        course_id: int,
        user_id: int | None,
    ):

        course = self.get_courseMB(course_id)

        if user_id is not None:

            if self.check_course_permissionMB(
                user_id,
                course_id,
                "course.update",
            ):
                return self.section_repository.get_sections_by_courseMB(
                    course_id
                )

            if (
                self.user_has_course_student_roleMB(
                    user_id,
                    course_id,
                )
                and course.status == "published"
            ):
                return self.section_repository.get_sections_by_courseMB(
                    course_id,
                    published_only=True,
                )

        if (
            course.status != "published"
            or course.visibility not in ("public", "unlisted")
        ):
            raise ResourceAccessDeniedErrorMB(
                "This course is not publicly available"
            )

        return self.section_repository.get_sections_by_courseMB(
            course_id,
            published_only=True,
        )

    def update_course_sectionMB(
        self,
        section_id: int,
        update_data: CourseSectionUpdateSchemaMB,
        user_id: int,
    ):

        section = self.get_sectionMB(section_id)
        course = self.get_course_for_sectionMB(section)

        if course.status == "archived":
            raise ValueError(
                "Archived course sections cannot be updated"
            )

        self.require_course_permissionMB(
            user_id,
            course.id,
            "course.update",
        )

        changes = update_data.model_dump(exclude_unset=True)

        if not changes:
            return section

        try:

            section = self.section_repository.update_course_sectionMB(
                section,
                changes,
            )

            self.commit_transactionMB()

            return section

        except Exception:
            self.db.rollback()
            raise

    def delete_course_sectionMB(
        self,
        section_id: int,
        user_id: int,
    ):

        section = self.get_sectionMB(section_id)
        course = self.get_course_for_sectionMB(section)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "course.update",
        )

        if self.lesson_repository.get_lessons_countMB(section.id):
            raise ValueError(
                "Cannot delete a section that contains lessons"
            )

        try:

            self.section_repository.delete_course_sectionMB(
                section
            )

            self.commit_transactionMB()

            return True

        except Exception:
            self.db.rollback()
            raise

    def reorder_course_sectionsMB(
        self,
        course_id: int,
        reorder_data: ContentReorderSchemaMB,
        user_id: int,
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            user_id,
            course_id,
            "course.update",
        )

        sections = self.section_repository.get_sections_by_courseMB(
            course_id
        )

        current_ids = {section.id for section in sections}

        if set(reorder_data.item_ids) != current_ids:
            raise ValueError(
                "Reorder list must contain every section in this course exactly once"
            )

        try:

            sections_by_id = {
                section.id: section
                for section in sections
            }

            temporary_position = (
                max(
                    (section.position for section in sections),
                    default=0,
                )
                + len(sections)
                + 1
            )

            for index, section_id in enumerate(
                reorder_data.item_ids,
                start=1,
            ):

                self.section_repository.update_section_positionMB(
                    sections_by_id[section_id],
                    temporary_position + index,
                )

            self.db.flush()

            for position, section_id in enumerate(
                reorder_data.item_ids,
                start=1,
            ):

                self.section_repository.update_section_positionMB(
                    sections_by_id[section_id],
                    position,
                )

            self.commit_transactionMB()

            return self.section_repository.get_sections_by_courseMB(
                course_id
            )

        except Exception:
            self.db.rollback()
            raise

    def publish_courseMB(
        self,
        course_id: int,
        user_id: int,
    ):

        course = self.get_courseMB(course_id)

        self.require_course_permissionMB(
            user_id,
            course_id,
            "course.publish",
        )

        if course.status == "archived":
            raise ValueError(
                "Archived courses cannot be published"
            )

        sections = self.section_repository.get_sections_by_courseMB(
            course_id,
            published_only=True,
        )

        if not sections:
            raise ValueError(
                "A course must contain at least one published section"
            )

        published_lessons = []

        for section in sections:
            published_lessons.extend(
                self.lesson_repository.get_published_lessonsMB(
                    section.id
                )
            )

        if not published_lessons:
            raise ValueError(
                "A course must contain at least one published lesson"
            )

        try:

            course.status = "published"
            course.published_at = datetime.now(timezone.utc)

            self.db.flush()
            self.commit_transactionMB()

            return course

        except Exception:
            self.db.rollback()
            raise

    def unpublish_courseMB(
        self,
        course_id: int,
        user_id: int,
    ):

        course = self.get_courseMB(course_id)

        self.require_course_permissionMB(
            user_id,
            course_id,
            "course.publish",
        )

        if course.status != "published":
            raise ValueError(
                "Only published courses can be unpublished"
            )

        try:

            course.status = "draft"
            course.published_at = None

            self.db.flush()
            self.commit_transactionMB()

            return course

        except Exception:
            self.db.rollback()
            raise


class LessonServiceMB(CourseContentBaseServiceMB):

    def create_lessonMB(
        self,
        section_id: int,
        lesson_data: LessonCreateSchemaMB,
        user_id: int,
    ):

        section = self.get_sectionMB(section_id)
        course = self.get_course_for_sectionMB(section)

        if course.status == "archived":
            raise ValueError(
                "Cannot add lessons to an archived course"
            )

        self.require_course_permissionMB(
            user_id,
            course.id,
            "lesson.create",
        )

        if (
            lesson_data.content_type in ("video", "external")
            and not lesson_data.video_url
        ):
            raise ValueError(
                "Video and external lessons require a URL"
            )

        try:

            position = (
                self.lesson_repository.get_next_lesson_positionMB(
                    section_id
                )
            )

            lesson = self.lesson_repository.create_lessonMB({
                "section_id": section_id,
                "title": lesson_data.title,
                "description": lesson_data.description,
                "content": lesson_data.content,
                "content_type": lesson_data.content_type,
                "video_url": lesson_data.video_url,
                "duration_minutes": lesson_data.duration_minutes,
                "position": position,
                "is_preview": lesson_data.is_preview,
                "is_published": False,
            })

            self.commit_transactionMB()

            return lesson

        except Exception:
            self.db.rollback()
            raise

    def get_lesson_detailsMB(
        self,
        lesson_id: int,
        user_id: int | None,
    ):

        lesson = self.get_lessonMB(lesson_id)

        self.validate_lesson_accessMB(
            lesson,
            user_id,
        )

        return lesson

    def get_section_lessonsMB(
        self,
        section_id: int,
        user_id: int | None,
    ):

        section = self.get_sectionMB(section_id)
        course = self.get_course_for_sectionMB(section)

        if user_id is not None:

            if self.check_course_permissionMB(
                user_id,
                course.id,
                "course.update",
            ):
                return self.lesson_repository.get_lessons_by_sectionMB(
                    section_id
                )

            if (
                self.user_has_course_student_roleMB(
                    user_id,
                    course.id,
                )
                and course.status == "published"
            ):
                return self.lesson_repository.get_lessons_by_sectionMB(
                    section_id,
                    published_only=True,
                )

        if (
            course.status != "published"
            or course.visibility not in ("public", "unlisted")
        ):
            raise ResourceAccessDeniedErrorMB(
                "This course content is not publicly available"
            )

        return [
            lesson
            for lesson in self.lesson_repository.get_lessons_by_sectionMB(
                section_id,
                published_only=True,
            )
            if lesson.is_preview
        ]

    def update_lessonMB(
        self,
        lesson_id: int,
        update_data: LessonUpdateSchemaMB,
        user_id: int,
    ):

        lesson = self.get_lessonMB(lesson_id)
        course = self.get_course_for_lessonMB(lesson)

        if course.status == "archived":
            raise ValueError(
                "Lessons in archived courses cannot be updated"
            )

        self.require_course_permissionMB(
            user_id,
            course.id,
            "lesson.update",
        )

        changes = update_data.model_dump(exclude_unset=True)

        if not changes:
            return lesson

        final_content_type = changes.get(
            "content_type",
            lesson.content_type,
        )

        final_video_url = changes.get(
            "video_url",
            lesson.video_url,
        )

        if (
            final_content_type in ("video", "external")
            and not final_video_url
        ):
            raise ValueError(
                "Video and external lessons require a URL"
            )

        try:

            lesson = self.lesson_repository.update_lessonMB(
                lesson,
                changes,
            )

            self.commit_transactionMB()

            return lesson

        except Exception:
            self.db.rollback()
            raise

    def delete_lessonMB(
        self,
        lesson_id: int,
        user_id: int,
    ):

        lesson = self.get_lessonMB(lesson_id)
        course = self.get_course_for_lessonMB(lesson)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "lesson.delete",
        )

        if self.material_repository.get_materials_countMB(lesson.id):
            raise ValueError(
                "Cannot delete a lesson that contains learning materials"
            )

        try:

            self.lesson_repository.delete_lessonMB(lesson)

            self.commit_transactionMB()

            return True

        except Exception:
            self.db.rollback()
            raise

    def publish_lessonMB(
        self,
        lesson_id: int,
        user_id: int,
    ):

        lesson = self.get_lessonMB(lesson_id)
        course = self.get_course_for_lessonMB(lesson)
        section = self.get_sectionMB(lesson.section_id)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "course.publish",
        )

        if course.status == "archived":
            raise ValueError(
                "Cannot publish lessons in an archived course"
            )

        if not section.is_published:
            raise ValueError(
                "Publish the section before publishing its lessons"
            )

        if (
            lesson.content_type == "text"
            and not lesson.content
        ):
            raise ValueError(
                "Text lessons require lesson content"
            )

        if (
            lesson.content_type in ("video", "external")
            and not lesson.video_url
        ):
            raise ValueError(
                "Video and external lessons require a URL"
            )

        try:

            lesson.is_published = True

            self.db.flush()
            self.commit_transactionMB()

            return lesson

        except Exception:
            self.db.rollback()
            raise

    def unpublish_lessonMB(
        self,
        lesson_id: int,
        user_id: int,
    ):

        lesson = self.get_lessonMB(lesson_id)
        course = self.get_course_for_lessonMB(lesson)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "course.publish",
        )

        try:

            lesson.is_published = False

            self.db.flush()
            self.commit_transactionMB()

            return lesson

        except Exception:
            self.db.rollback()
            raise

    def reorder_lessonsMB(
        self,
        section_id: int,
        reorder_data: ContentReorderSchemaMB,
        user_id: int,
    ):

        section = self.get_sectionMB(section_id)
        course = self.get_course_for_sectionMB(section)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "lesson.update",
        )

        lessons = self.lesson_repository.get_lessons_by_sectionMB(
            section_id
        )

        current_ids = {lesson.id for lesson in lessons}

        if set(reorder_data.item_ids) != current_ids:
            raise ValueError(
                "Reorder list must contain every lesson in this section exactly once"
            )

        try:

            lessons_by_id = {
                lesson.id: lesson
                for lesson in lessons
            }

            temporary_position = (
                max(
                    (lesson.position for lesson in lessons),
                    default=0,
                )
                + len(lessons)
                + 1
            )

            for index, lesson_id in enumerate(
                reorder_data.item_ids,
                start=1,
            ):

                self.lesson_repository.update_lesson_positionMB(
                    lessons_by_id[lesson_id],
                    temporary_position + index,
                )

            self.db.flush()

            for position, lesson_id in enumerate(
                reorder_data.item_ids,
                start=1,
            ):

                self.lesson_repository.update_lesson_positionMB(
                    lessons_by_id[lesson_id],
                    position,
                )

            self.commit_transactionMB()

            return self.lesson_repository.get_lessons_by_sectionMB(
                section_id
            )

        except Exception:
            self.db.rollback()
            raise


class LessonMaterialServiceMB(CourseContentBaseServiceMB):

    def add_lesson_materialMB(
        self,
        lesson_id: int,
        material_data: LessonMaterialCreateSchemaMB,
        user_id: int,
    ):

        lesson = self.get_lessonMB(lesson_id)
        course = self.get_course_for_lessonMB(lesson)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "file.upload",
        )

        stored_file_id_match = re.fullmatch(
            r"/api/v1/files/([1-9][0-9]*)/download",
            material_data.file_url,
        )

        if stored_file_id_match:

            stored_file_id = int(
                stored_file_id_match.group(1)
            )

            stored_file = self.file_repository.get_file_by_idMB(
                stored_file_id
            )

            if not stored_file:
                raise UserNotFoundErrorMB(
                    "Uploaded file was not found"
                )

            owns_file = stored_file.uploaded_by == user_id

            can_read_all_files = (
                self.authorization_service.check_user_permissionMB(
                    user_id=user_id,
                    permission_code="file.read",
                    scope_type="system",
                    scope_id=None,
                )
            )

            if not owns_file and not can_read_all_files:
                raise PermissionDeniedErrorMB(
                    "You cannot attach a file uploaded by another user"
                )

            if (
                stored_file.file_size != material_data.file_size
                or stored_file.file_extension.lstrip(".").lower()
                != material_data.file_type.lower()
            ):
                raise ValueError(
                    "Material metadata does not match the uploaded file"
                )

        try:

            material = self.material_repository.create_lesson_materialMB({
                "lesson_id": lesson_id,
                "title": material_data.title,
                "file_url": material_data.file_url,
                "file_type": material_data.file_type,
                "file_size": material_data.file_size,
            })

            self.commit_transactionMB()

            return material

        except Exception:
            self.db.rollback()
            raise

    def get_lesson_materialsMB(
        self,
        lesson_id: int,
        user_id: int | None,
    ):

        lesson = self.get_lessonMB(lesson_id)

        self.validate_lesson_accessMB(
            lesson,
            user_id,
        )

        return self.material_repository.get_materials_by_lessonMB(
            lesson_id
        )

    def delete_lesson_materialMB(
        self,
        material_id: int,
        user_id: int,
    ):

        material = self.get_materialMB(material_id)
        lesson = self.get_lessonMB(material.lesson_id)
        course = self.get_course_for_lessonMB(lesson)

        self.require_course_permissionMB(
            user_id,
            course.id,
            "file.delete",
        )

        try:

            self.material_repository.delete_lesson_materialMB(
                material
            )

            self.commit_transactionMB()

            return True

        except Exception:
            self.db.rollback()
            raise

    def validate_material_accessMB(
        self,
        material_id: int,
        user_id: int | None,
    ):

        material = self.get_materialMB(material_id)
        lesson = self.get_lessonMB(material.lesson_id)

        self.validate_lesson_accessMB(
            lesson,
            user_id,
        )

        return material
