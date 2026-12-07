import logging

from sqlalchemy.orm import Session

from app_resource.repositories.enrollment_repository import (
    EnrollmentRepositoryMB,
)
from app_resource.services.notification_service import (
    NotificationServiceMB,
)

logger = logging.getLogger(__name__)

class LMSNotificationEventServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.notification_service = NotificationServiceMB(db)
        self.enrollment_repository = EnrollmentRepositoryMB(db)

    def create_user_eventMB(
        self,
        user_id: int,
        title: str,
        message: str,
        notification_type: str,
        related_resource_type: str,
        related_resource_id: int,
        event_key: str,
    ):

        existing_notification = (
            self.notification_service.notification_repository
            .get_notification_by_event_keyMB(
                user_id=user_id,
                event_key=event_key,
            )
        )

        if existing_notification:
            return existing_notification, False

        notification = (
            self.notification_service.create_user_notificationMB(
                user_id=user_id,
                title=title,
                message=message,
                notification_type=notification_type,
                related_resource_type=related_resource_type,
                related_resource_id=related_resource_id,
                event_key=event_key,
                commit=False,
                send_email=False,
            )
        )

        return notification, True

    def create_course_eventMB(
        self,
        course_id: int,
        title: str,
        message: str,
        notification_type: str,
        related_resource_type: str,
        related_resource_id: int,
        event_key: str,
    ):

        page = 1
        page_size = 100
        notification_events = []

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

                notification_event = self.create_user_eventMB(
                    user_id=enrollment.student_id,
                    title=title,
                    message=message,
                    notification_type=notification_type,
                    related_resource_type=related_resource_type,
                    related_resource_id=related_resource_id,
                    event_key=(
                        f"{event_key}:user:{enrollment.student_id}"
                    ),
                )

                notification_events.append(
                    notification_event
                )

            if page * page_size >= total:
                break

            page += 1

        return notification_events

    def send_created_notification_emailsMB(
        self,
        notification_events: list,
    ):

        for notification, is_new in notification_events:

            if not is_new:
                continue

            try:

                self.notification_service.send_notification_emailMB(
                    notification.id
                )

            except Exception:

                logger.exception(
                    "Optional LMS notification email failed for notification ID %s",
                    notification.id,
                )