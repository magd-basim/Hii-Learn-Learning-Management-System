
import logging
import os
from datetime import datetime, timezone
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    ResourceAccessDeniedErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.repositories.notification_repository import (
    NotificationRepositoryMB,
)
from app_resource.services.email_service import EmailServiceMB


logger = logging.getLogger(__name__)


class NotificationServiceMB:

    VALID_NOTIFICATION_TYPES = {
        "enrollment_confirmation",
        "course_announcement",
        "assignment_published",
        "submission_confirmation",
        "assignment_graded",
        "instructor_feedback",
        "course_completed",
        "certificate_issued",
        "system",
    }

    def __init__(self, db: Session):

        self.db = db
        self.notification_repository = NotificationRepositoryMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)
        self.email_service = EmailServiceMB()

    def get_userMB(self, user_id: int):

        user = self.db.get(UserModelMB, user_id)

        if not user:
            raise UserNotFoundErrorMB(
                "Notification recipient was not found"
            )

        return user

    def get_notificationMB(
        self,
        notification_id: int,
    ):

        notification = (
            self.notification_repository.get_notification_by_idMB(
                notification_id
            )
        )

        if not notification:
            raise UserNotFoundErrorMB(
                "Notification not found"
            )

        return notification

    def validate_notification_typeMB(
        self,
        notification_type: str,
    ):

        if notification_type not in self.VALID_NOTIFICATION_TYPES:
            raise ValueError(
                "Unsupported notification type"
            )

    def create_user_notificationMB(
        self,
        user_id: int,
        title: str,
        message: str,
        notification_type: str,
        related_resource_type: str | None = None,
        related_resource_id: int | None = None,
        event_key: str | None = None,
        commit: bool = True,
        send_email: bool = False,
    ):

        user = self.get_userMB(user_id)

        self.validate_notification_typeMB(
            notification_type
        )

        normalized_title = title.strip()
        normalized_message = message.strip()

        if not normalized_title or not normalized_message:
            raise ValueError(
                "Notification title and message are required"
            )

        if len(normalized_title) > 200:
            raise ValueError(
                "Notification title cannot exceed 200 characters"
            )

        if event_key:

            existing_notification = (
                self.notification_repository.get_notification_by_event_keyMB(
                    user_id,
                    event_key,
                )
            )

            if existing_notification:
                return existing_notification

        notification_data = {
            "user_id": user.id,
            "title": normalized_title,
            "message": normalized_message,
            "notification_type": notification_type,
            "related_resource_type": related_resource_type,
            "related_resource_id": related_resource_id,
            "event_key": event_key,
            "is_read": False,
            "read_at": None,
        }

        try:

            if event_key:

                with self.db.begin_nested():

                    notification = (
                        self.notification_repository.create_notificationMB(
                            notification_data
                        )
                    )

            else:

                notification = (
                    self.notification_repository.create_notificationMB(
                        notification_data
                    )
                )

            if commit:
                self.db.commit()
                self.db.refresh(notification)

            if commit and send_email:
                self.send_notification_emailMB(
                    notification.id
                )

            return notification

        except IntegrityError:

            if commit:
                self.db.rollback()

            if event_key:

                existing_notification = (
                    self.notification_repository.get_notification_by_event_keyMB(
                        user_id,
                        event_key,
                    )
                )

                if existing_notification:
                    return existing_notification

            raise

        except Exception:

            if commit:
                self.db.rollback()

            raise

    def get_user_notificationsMB(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False,
    ):

        self.get_userMB(user_id)

        if page < 1:
            raise ValueError(
                "Page must be greater than zero"
            )

        if page_size < 1 or page_size > 100:
            raise ValueError(
                "Page size must be between 1 and 100"
            )

        items, total = (
            self.notification_repository.get_user_notificationsMB(
                user_id=user_id,
                page=page,
                page_size=page_size,
                unread_only=unread_only,
            )
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_unread_notification_countMB(
        self,
        user_id: int,
    ):

        self.get_userMB(user_id)

        return {
            "unread_count": (
                self.notification_repository.count_unread_notificationsMB(
                    user_id
                )
            )
        }

    def mark_notification_as_readMB(
        self,
        notification_id: int,
        requesting_user_id: int,
    ):

        notification = self.get_notificationMB(
            notification_id
        )

        if notification.user_id != requesting_user_id:
            raise ResourceAccessDeniedErrorMB(
                "You cannot modify another user's notification"
            )

        if notification.is_read:
            return notification

        try:

            notification = (
                self.notification_repository.mark_notification_as_readMB(
                    notification,
                    datetime.now(timezone.utc),
                )
            )

            self.db.commit()
            self.db.refresh(notification)

            return notification

        except Exception:
            self.db.rollback()
            raise

    def mark_all_notifications_as_readMB(
        self,
        user_id: int,
    ):

        self.get_userMB(user_id)

        try:

            updated_count = (
                self.notification_repository.mark_all_notifications_as_readMB(
                    user_id=user_id,
                    read_at=datetime.now(timezone.utc),
                )
            )

            self.db.commit()

            return {
                "updated_count": updated_count,
            }

        except Exception:
            self.db.rollback()
            raise

    def delete_notificationMB(
        self,
        notification_id: int,
        requesting_user_id: int,
    ):

        notification = self.get_notificationMB(
            notification_id
        )

        if notification.user_id != requesting_user_id:
            raise ResourceAccessDeniedErrorMB(
                "You cannot delete another user's notification"
            )

        try:

            self.notification_repository.delete_notificationMB(
                notification
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def send_notification_emailMB(
        self,
        notification_id: int,
    ) -> bool:

        email_enabled = (
            os.getenv(
                "HII_LEARN_NOTIFICATION_EMAIL_ENABLED",
                "False",
            ).strip().lower() == "true"
        )

        if not email_enabled:
            return False

        notification = self.get_notificationMB(
            notification_id
        )

        user = self.get_userMB(
            notification.user_id
        )

        if not user.email:
            return False

        try:

            self.email_service.send_emailMB(
                recipient=user.email,
                subject=f"Hii Learn - {notification.title}",
                body=notification.message,
            )

            return True

        except Exception:

            logger.exception(
                "Notification email delivery failed for notification ID %s",
                notification_id,
            )

            return False

    def notify_course_studentsMB(
        self,
        course_id: int,
        title: str,
        message: str,
        notification_type: str,
        related_resource_type: str | None = None,
        related_resource_id: int | None = None,
        event_key: str | None = None,
        commit: bool = True,
        send_email: bool = False,
    ):

        self.validate_notification_typeMB(
            notification_type
        )

        if not event_key:
            raise ValueError(
                "An event key is required for course-wide notifications"
            )

        page = 1
        page_size = 100
        created_notifications = []

        try:

            while True:

                enrollments, total = (
                    self.enrollment_repository.get_course_enrollmentsMB(
                        course_id=course_id,
                        page=page,
                        page_size=page_size,
                        status="active",
                    )
                )

                for enrollment in enrollments:

                    notification = (
                        self.create_user_notificationMB(
                            user_id=enrollment.student_id,
                            title=title,
                            message=message,
                            notification_type=notification_type,
                            related_resource_type=related_resource_type,
                            related_resource_id=related_resource_id,
                            event_key=(
                                f"{event_key}:user:{enrollment.student_id}"
                            ),
                            commit=False,
                            send_email=False,
                        )
                    )

                    created_notifications.append(
                        notification
                    )

                if page * page_size >= total:
                    break

                page += 1

            if commit:

                self.db.commit()

                for notification in created_notifications:
                    self.db.refresh(notification)

                if send_email:

                    for notification in created_notifications:
                        self.send_notification_emailMB(
                            notification.id
                        )

            return created_notifications

        except Exception:

            if commit:
                self.db.rollback()

            raise
