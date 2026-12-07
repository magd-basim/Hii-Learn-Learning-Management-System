
import pytest

from app_resource.core.exceptions import (
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.notification import NotificationModelMB
from app_resource.models.user import UserModelMB
from app_resource.services.notification_service import (
    NotificationServiceMB,
)


def create_notification_userMB(
    db_session,
    username: str,
):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password=None,
        first_name="Notification",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def test_create_user_notificationMB(db_session):

    user = create_notification_userMB(
        db_session,
        "notificationuser",
    )

    service = NotificationServiceMB(db_session)

    notification = service.create_user_notificationMB(
        user_id=user.id,
        title="Enrollment Confirmed",
        message="Your course enrollment has been confirmed.",
        notification_type="enrollment_confirmation",
        related_resource_type="course",
        related_resource_id=10,
        event_key="enrollment:10:user:1",
    )

    assert notification.id is not None
    assert notification.user_id == user.id
    assert notification.is_read is False
    assert notification.read_at is None


def test_duplicate_event_does_not_create_duplicate_notificationMB(
    db_session,
):

    user = create_notification_userMB(
        db_session,
        "notificationduplicate",
    )

    service = NotificationServiceMB(db_session)

    first_notification = service.create_user_notificationMB(
        user_id=user.id,
        title="Submission Received",
        message="Your submission was received.",
        notification_type="submission_confirmation",
        related_resource_type="submission",
        related_resource_id=15,
        event_key="submission:15:received",
    )

    second_notification = service.create_user_notificationMB(
        user_id=user.id,
        title="Submission Received",
        message="Your submission was received.",
        notification_type="submission_confirmation",
        related_resource_type="submission",
        related_resource_id=15,
        event_key="submission:15:received",
    )

    total = (
        db_session.query(NotificationModelMB)
        .filter(
            NotificationModelMB.user_id == user.id,
            NotificationModelMB.event_key == "submission:15:received",
        )
        .count()
    )

    assert first_notification.id == second_notification.id
    assert total == 1


def test_user_can_only_read_own_notificationsMB(db_session):

    first_user = create_notification_userMB(
        db_session,
        "notificationowner",
    )

    second_user = create_notification_userMB(
        db_session,
        "notificationoutsider",
    )

    service = NotificationServiceMB(db_session)

    notification = service.create_user_notificationMB(
        user_id=first_user.id,
        title="Private Notification",
        message="This notification belongs to another user.",
        notification_type="system",
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        service.mark_notification_as_readMB(
            notification_id=notification.id,
            requesting_user_id=second_user.id,
        )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        service.delete_notificationMB(
            notification_id=notification.id,
            requesting_user_id=second_user.id,
        )


def test_unread_count_and_mark_all_as_readMB(db_session):

    user = create_notification_userMB(
        db_session,
        "notificationreadall",
    )

    service = NotificationServiceMB(db_session)

    for index in range(3):

        service.create_user_notificationMB(
            user_id=user.id,
            title=f"Notification {index}",
            message=f"Notification message {index}.",
            notification_type="system",
            event_key=f"system:event:{index}",
        )

    unread_result = service.get_unread_notification_countMB(
        user.id
    )

    assert unread_result["unread_count"] == 3

    update_result = service.mark_all_notifications_as_readMB(
        user.id
    )

    assert update_result["updated_count"] == 3

    unread_result = service.get_unread_notification_countMB(
        user.id
    )

    assert unread_result["unread_count"] == 0


def test_mark_single_notification_as_readMB(db_session):

    user = create_notification_userMB(
        db_session,
        "notificationsingleread",
    )

    service = NotificationServiceMB(db_session)

    notification = service.create_user_notificationMB(
        user_id=user.id,
        title="Read This",
        message="This notification will be marked as read.",
        notification_type="system",
    )

    updated_notification = (
        service.mark_notification_as_readMB(
            notification.id,
            user.id,
        )
    )

    assert updated_notification.is_read is True
    assert updated_notification.read_at is not None


def test_course_students_receive_event_notificationMB(
    db_session,
):

    instructor = create_notification_userMB(
        db_session,
        "notificationinstructor",
    )

    student_one = create_notification_userMB(
        db_session,
        "notificationstudentone",
    )

    student_two = create_notification_userMB(
        db_session,
        "notificationstudenttwo",
    )

    course = CourseModelMB(
        title="Notification Course",
        slug="notification-course",
        description="Course for notification event tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="published",
        visibility="public",
        created_by=instructor.id,
    )

    db_session.add(course)
    db_session.flush()

    db_session.add_all([
        EnrollmentModelMB(
            student_id=student_one.id,
            course_id=course.id,
            status="active",
        ),
        EnrollmentModelMB(
            student_id=student_two.id,
            course_id=course.id,
            status="active",
        ),
    ])

    db_session.flush()

    service = NotificationServiceMB(db_session)

    notifications = service.notify_course_studentsMB(
        course_id=course.id,
        title="New Course Announcement",
        message="A new announcement has been published.",
        notification_type="course_announcement",
        related_resource_type="course",
        related_resource_id=course.id,
        event_key="course:notification-course:announcement:1",
    )

    assert len(notifications) == 2

    recipient_ids = {
        notification.user_id
        for notification in notifications
    }

    assert recipient_ids == {
        student_one.id,
        student_two.id,
    }


def test_email_failure_does_not_raise_business_errorMB(
    db_session,
    monkeypatch,
):

    user = create_notification_userMB(
        db_session,
        "notificationemailfailure",
    )

    service = NotificationServiceMB(db_session)

    notification = service.create_user_notificationMB(
        user_id=user.id,
        title="Email Failure Test",
        message="The database notification must remain saved.",
        notification_type="system",
    )

    monkeypatch.setenv(
        "HII_LEARN_NOTIFICATION_EMAIL_ENABLED",
        "True",
    )

    def fail_send_emailMB(**kwargs):

        raise RuntimeError(
            "Simulated SMTP failure"
        )

    monkeypatch.setattr(
        service.email_service,
        "send_emailMB",
        fail_send_emailMB,
    )

    result = service.send_notification_emailMB(
        notification.id
    )

    assert result is False

    saved_notification = db_session.get(
        NotificationModelMB,
        notification.id,
    )

    assert saved_notification is not None
    assert saved_notification.title == "Email Failure Test"
