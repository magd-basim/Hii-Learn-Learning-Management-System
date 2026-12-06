
from datetime import datetime, timedelta, timezone
from math import ceil

from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.course_communication import (
    AnnouncementModelMB,
    DiscussionReplyModelMB,
    DiscussionThreadModelMB,
)
from app_resource.repositories.course_communication_repository import (
    AnnouncementRepositoryMB,
    DiscussionRepositoryMB,
)
from app_resource.repositories.course_content_repository import (
    LessonRepositoryMB,
    CourseSectionRepositoryMB,
)
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


def is_course_staffMB(
    authorization_service: AuthorizationServiceMB,
    user_id: int,
    course_id: int,
) -> bool:

    if authorization_service.check_user_roleMB(
        user_id=user_id,
        role_code="instructor",
        scope_type="course",
        scope_id=course_id,
    ):
        return True

    if authorization_service.check_user_roleMB(
        user_id=user_id,
        role_code="assistant_instructor",
        scope_type="course",
        scope_id=course_id,
    ):
        return True

    return authorization_service.check_user_permissionMB(
        user_id=user_id,
        permission_code="announcement.read",
        scope_type="system",
        scope_id=None,
    )


class AnnouncementServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.announcement_repository = AnnouncementRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

    def get_courseMB(self, course_id: int):

        course = self.db.get(CourseModelMB, course_id)

        if not course:
            raise UserNotFoundErrorMB("Course not found")

        return course

    def check_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ) -> bool:

        if self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
            scope_id=None,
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
                "You do not have permission to perform this course action"
            )

    def require_course_communication_accessMB(
        self,
        user_id: int,
        course_id: int,
    ):

        course = self.get_courseMB(course_id)

        enrollment = (
            self.enrollment_repository.get_active_enrollmentMB(
                student_id=user_id,
                course_id=course_id,
            )
        )

        is_staff = is_course_staffMB(
            self.authorization_service,
            user_id,
            course_id,
        )

        if not enrollment and not is_staff:
            raise ResourceAccessDeniedErrorMB(
                "Active course enrollment is required to access announcements"
            )

        return course, enrollment

    def get_announcementMB(
        self,
        announcement_id: int,
    ):

        announcement = (
            self.announcement_repository.get_announcement_by_idMB(
                announcement_id
            )
        )

        if not announcement:
            raise UserNotFoundErrorMB(
                "Announcement not found"
            )

        return announcement

    def require_announcement_managementMB(
        self,
        announcement: AnnouncementModelMB,
        user_id: int,
        permission_code: str,
    ):

        self.require_course_permissionMB(
            user_id=user_id,
            course_id=announcement.course_id,
            permission_code=permission_code,
        )

    def create_course_announcementMB(
        self,
        course_id: int,
        announcement_data,
        created_by: int,
    ):

        self.get_courseMB(course_id)

        self.require_course_permissionMB(
            created_by,
            course_id,
            "announcement.create",
        )

        try:

            announcement = (
                self.announcement_repository.create_announcementMB({
                    "course_id": course_id,
                    "created_by": created_by,
                    "title": announcement_data.title,
                    "content": announcement_data.content,
                    "is_published": False,
                    "published_at": None,
                })
            )

            self.db.commit()
            self.db.refresh(announcement)

            return announcement

        except Exception:
            self.db.rollback()
            raise

    def get_course_announcementsMB(
        self,
        course_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError("Invalid pagination values")

        self.require_course_communication_accessMB(
            requesting_user_id,
            course_id,
        )

        is_staff = is_course_staffMB(
            self.authorization_service,
            requesting_user_id,
            course_id,
        )

        can_read_drafts = is_staff and (
            self.check_course_permissionMB(
                requesting_user_id,
                course_id,
                "announcement.update",
            )
        )

        announcements, total = (
            self.announcement_repository.get_course_announcementsMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
                published_only=not can_read_drafts,
            )
        )

        return {
            "items": announcements,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def update_course_announcementMB(
        self,
        announcement_id: int,
        update_data,
        requesting_user_id: int,
    ):

        announcement = self.get_announcementMB(
            announcement_id
        )

        self.require_announcement_managementMB(
            announcement,
            requesting_user_id,
            "announcement.update",
        )

        update_values = update_data.model_dump(
            exclude_unset=True
        )

        if not update_values:
            return announcement

        try:

            announcement = (
                self.announcement_repository.update_announcementMB(
                    announcement,
                    update_values,
                )
            )

            self.db.commit()
            self.db.refresh(announcement)

            return announcement

        except Exception:
            self.db.rollback()
            raise

    def publish_course_announcementMB(
        self,
        announcement_id: int,
        requesting_user_id: int,
    ):

        announcement = self.get_announcementMB(
            announcement_id
        )

        self.require_announcement_managementMB(
            announcement,
            requesting_user_id,
            "announcement.publish",
        )

        if announcement.is_published:
            return announcement

        try:

            announcement = (
                self.announcement_repository.publish_announcementMB(
                    announcement,
                    datetime.now(timezone.utc),
                )
            )

            self.db.commit()
            self.db.refresh(announcement)

            return announcement

        except Exception:
            self.db.rollback()
            raise

    def delete_course_announcementMB(
        self,
        announcement_id: int,
        requesting_user_id: int,
    ):

        announcement = self.get_announcementMB(
            announcement_id
        )

        self.require_announcement_managementMB(
            announcement,
            requesting_user_id,
            "announcement.delete",
        )

        try:

            self.announcement_repository.delete_announcementMB(
                announcement
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise


class DiscussionServiceMB:

    REPLY_EDIT_WINDOW_MINUTES = 15

    def __init__(self, db: Session):

        self.db = db
        self.discussion_repository = DiscussionRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.lesson_repository = LessonRepositoryMB(db)
        self.section_repository = CourseSectionRepositoryMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

    def get_courseMB(self, course_id: int):

        course = self.db.get(CourseModelMB, course_id)

        if not course:
            raise UserNotFoundErrorMB("Course not found")

        return course

    def get_threadMB(self, thread_id: int):

        thread = self.discussion_repository.get_thread_by_idMB(
            thread_id
        )

        if not thread:
            raise UserNotFoundErrorMB(
                "Discussion thread not found"
            )

        return thread

    def get_replyMB(self, reply_id: int):

        reply = (
            self.discussion_repository.get_discussion_reply_by_idMB(
                reply_id
            )
        )

        if not reply:
            raise UserNotFoundErrorMB(
                "Discussion reply not found"
            )

        return reply

    def check_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ) -> bool:

        if self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        ):
            return True

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
            scope_id=None,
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
                "You do not have permission to perform this discussion action"
            )

    def validate_discussion_accessMB(
        self,
        course_id: int,
        user_id: int,
        require_enrollment: bool = False,
    ):

        course = self.get_courseMB(course_id)

        enrollment = (
            self.enrollment_repository.get_active_enrollmentMB(
                student_id=user_id,
                course_id=course_id,
            )
        )

        is_staff = is_course_staffMB(
            self.authorization_service,
            user_id,
            course_id,
        )

        if not enrollment and not is_staff:
            raise PermissionDeniedErrorMB(
                "Active enrollment is required to access and participate in discussions"
            )

        if require_enrollment and not enrollment and not is_staff:
            raise PermissionDeniedErrorMB(
                "Active enrollment is required to participate in discussions"
            )

        if (
            course.visibility == "private"
            and not enrollment
            and not is_staff
        ):
            raise ResourceAccessDeniedErrorMB(
                "This course is private"
            )

        return course, enrollment

    def validate_lesson_in_courseMB(
        self,
        lesson_id: int | None,
        course_id: int,
    ):

        if lesson_id is None:
            return None

        lesson = self.lesson_repository.get_lesson_by_idMB(
            lesson_id
        )

        if not lesson:
            raise UserNotFoundErrorMB(
                "Lesson not found"
            )

        section = self.section_repository.get_section_by_idMB(
            lesson.section_id
        )

        if not section or section.course_id != course_id:
            raise ResourceAccessDeniedErrorMB(
                "The selected lesson does not belong to this course"
            )

        return lesson

    def validate_thread_accessMB(
        self,
        thread: DiscussionThreadModelMB,
        user_id: int,
        require_enrollment: bool = False,
    ):

        self.validate_discussion_accessMB(
            course_id=thread.course_id,
            user_id=user_id,
            require_enrollment=require_enrollment,
        )

        return thread

    def require_thread_moderationMB(
        self,
        thread: DiscussionThreadModelMB,
        user_id: int,
        permission_code: str,
    ):

        self.require_course_permissionMB(
            user_id,
            thread.course_id,
            permission_code,
        )

    def create_discussion_threadMB(
        self,
        course_id: int,
        thread_data,
        created_by: int,
    ):

        self.validate_discussion_accessMB(
            course_id,
            created_by,
            require_enrollment=True,
        )

        self.require_course_permissionMB(
            created_by,
            course_id,
            "discussion.create",
        )

        self.validate_lesson_in_courseMB(
            thread_data.lesson_id,
            course_id,
        )

        try:

            thread = (
                self.discussion_repository.create_discussion_threadMB({
                    "course_id": course_id,
                    "lesson_id": thread_data.lesson_id,
                    "created_by": created_by,
                    "title": thread_data.title,
                    "content": thread_data.content,
                    "status": "open",
                })
            )

            self.db.commit()
            self.db.refresh(thread)

            return thread

        except Exception:
            self.db.rollback()
            raise

    def get_course_discussionsMB(
        self,
        course_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError("Invalid pagination values")

        self.validate_discussion_accessMB(
            course_id,
            requesting_user_id,
        )

        threads, total = (
            self.discussion_repository.get_course_discussion_threadsMB(
                course_id=course_id,
                page=page,
                page_size=page_size,
            )
        )

        return {
            "items": threads,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_discussion_thread_detailsMB(
        self,
        thread_id: int,
        requesting_user_id: int,
        page: int = 1,
        page_size: int = 50,
    ):

        if page < 1 or page_size < 1 or page_size > 100:
            raise ValueError("Invalid pagination values")

        thread = self.get_threadMB(thread_id)

        self.validate_thread_accessMB(
            thread,
            requesting_user_id,
        )

        replies, total = (
            self.discussion_repository.get_thread_repliesMB(
                thread_id=thread_id,
                page=page,
                page_size=page_size,
            )
        )

        return {
            "thread": thread,
            "replies": {
                "items": replies,
                "total": total,
                "page": page,
                "page_size": page_size,
                "pages": ceil(total / page_size) if total else 0,
            },
        }

    def update_discussion_threadMB(
        self,
        thread_id: int,
        update_data,
        requesting_user_id: int,
    ):

        thread = self.get_threadMB(thread_id)

        self.validate_thread_accessMB(
            thread,
            requesting_user_id,
            require_enrollment=True,
        )

        is_owner = thread.created_by == requesting_user_id

        is_moderator = self.check_course_permissionMB(
            requesting_user_id,
            thread.course_id,
            "discussion.update",
        )

        if not is_owner and not is_moderator:
            raise PermissionDeniedErrorMB(
                "You cannot edit another user's discussion"
            )

        if thread.status == "closed" and not is_moderator:
            raise PermissionDeniedErrorMB(
                "Closed discussions cannot be edited"
            )

        update_values = update_data.model_dump(
            exclude_unset=True
        )

        if not update_values:
            return thread

        try:

            thread = (
                self.discussion_repository.update_discussion_threadMB(
                    thread,
                    update_values,
                )
            )

            self.db.commit()
            self.db.refresh(thread)

            return thread

        except Exception:
            self.db.rollback()
            raise

    def close_discussion_threadMB(
        self,
        thread_id: int,
        requesting_user_id: int,
    ):

        thread = self.get_threadMB(thread_id)

        self.validate_thread_accessMB(
            thread,
            requesting_user_id,
        )

        self.require_thread_moderationMB(
            thread,
            requesting_user_id,
            "discussion.close",
        )

        if thread.status == "closed":
            return thread

        try:

            thread = (
                self.discussion_repository.close_discussion_threadMB(
                    thread
                )
            )

            self.db.commit()
            self.db.refresh(thread)

            return thread

        except Exception:
            self.db.rollback()
            raise

    def delete_discussion_threadMB(
        self,
        thread_id: int,
        requesting_user_id: int,
    ):

        thread = self.get_threadMB(thread_id)

        self.validate_thread_accessMB(
            thread,
            requesting_user_id,
        )

        is_owner = thread.created_by == requesting_user_id

        is_moderator = self.check_course_permissionMB(
            requesting_user_id,
            thread.course_id,
            "discussion.delete",
        )

        if not is_owner and not is_moderator:
            raise PermissionDeniedErrorMB(
                "You cannot delete another user's discussion"
            )

        try:

            self.discussion_repository.delete_discussion_threadMB(
                thread
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def create_discussion_replyMB(
        self,
        thread_id: int,
        reply_data,
        created_by: int,
    ):

        thread = self.get_threadMB(thread_id)

        self.validate_thread_accessMB(
            thread,
            created_by,
            require_enrollment=True,
        )

        self.require_course_permissionMB(
            created_by,
            thread.course_id,
            "discussion_reply.create",
        )

        if thread.status != "open":
            raise PermissionDeniedErrorMB(
                "Closed discussions do not accept new replies"
            )

        parent_reply_id = reply_data.parent_reply_id

        if parent_reply_id is not None:

            parent_reply = self.get_replyMB(
                parent_reply_id
            )

            if parent_reply.thread_id != thread.id:
                raise ResourceAccessDeniedErrorMB(
                    "The parent reply belongs to another discussion"
                )

            if parent_reply.parent_reply_id is not None:
                raise PermissionDeniedErrorMB(
                    "Only one-level reply relationships are supported"
                )

        try:

            reply = (
                self.discussion_repository.create_discussion_replyMB({
                    "thread_id": thread.id,
                    "created_by": created_by,
                    "content": reply_data.content,
                    "parent_reply_id": parent_reply_id,
                })
            )

            self.db.commit()
            self.db.refresh(reply)

            return reply

        except Exception:
            self.db.rollback()
            raise

    def validate_reply_edit_permissionMB(
        self,
        reply: DiscussionReplyModelMB,
        requesting_user_id: int,
    ):

        thread = self.get_threadMB(reply.thread_id)

        self.validate_thread_accessMB(
            thread,
            requesting_user_id,
            require_enrollment=True,
        )

        is_moderator = self.check_course_permissionMB(
            requesting_user_id,
            thread.course_id,
            "discussion_reply.update",
        )

        if is_moderator:
            return thread

        if reply.created_by != requesting_user_id:
            raise PermissionDeniedErrorMB(
                "You cannot modify another user's reply"
            )

        current_time = datetime.now(timezone.utc)
        created_at = reply.created_at

        if created_at.tzinfo is None:
            created_at = created_at.replace(
                tzinfo=timezone.utc
            )

        edit_deadline = created_at + timedelta(
            minutes=self.REPLY_EDIT_WINDOW_MINUTES
        )

        if current_time > edit_deadline:
            raise PermissionDeniedErrorMB(
                "The reply editing time limit has expired"
            )

        return thread

    def update_discussion_replyMB(
        self,
        reply_id: int,
        update_data,
        requesting_user_id: int,
    ):

        reply = self.get_replyMB(reply_id)

        self.validate_reply_edit_permissionMB(
            reply,
            requesting_user_id,
        )

        try:

            reply = (
                self.discussion_repository.update_discussion_replyMB(
                    reply,
                    {
                        "content": update_data.content,
                    },
                )
            )

            self.db.commit()
            self.db.refresh(reply)

            return reply

        except Exception:
            self.db.rollback()
            raise

    def delete_discussion_replyMB(
        self,
        reply_id: int,
        requesting_user_id: int,
    ):

        reply = self.get_replyMB(reply_id)

        self.validate_reply_edit_permissionMB(
            reply,
            requesting_user_id,
        )

        try:

            self.discussion_repository.delete_discussion_replyMB(
                reply
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise
