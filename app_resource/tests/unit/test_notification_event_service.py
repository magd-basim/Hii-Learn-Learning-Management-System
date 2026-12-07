from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.notification import NotificationModelMB
from app_resource.models.user import UserModelMB
from app_resource.services.notification_event_service import (
    LMSNotificationEventServiceMB,
)
from app_resource.services.notification_service import (
    NotificationServiceMB,
)

def create_notification_event_userMB(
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

def test_user_notification_event_is_idempotentMB(
    db_session,
):

    user = create_notification_event_userMB(
        db_session,
        "event_idempotent_user",
    )

    service = LMSNotificationEventServiceMB(
        db_session
    )

    first_notification, first_created = (
        service.create_user_eventMB(
            user_id=user.id,
            title="Enrollment confirmed",
            message="Your enrollment is active.",
            notification_type="enrollment_confirmation",
            related_resource_type="course",
            related_resource_id=100,
            event_key="enrollment:100:active:test",
        )
    )

    second_notification, second_created = (
        service.create_user_eventMB(
            user_id=user.id,
            title="Enrollment confirmed",
            message="Your enrollment is active.",
            notification_type="enrollment_confirmation",
            related_resource_type="course",
            related_resource_id=100,
            event_key="enrollment:100:active:test",
        )
    )

    total = (
        db_session.query(NotificationModelMB)
        .filter(
            NotificationModelMB.user_id == user.id,
            NotificationModelMB.event_key == "enrollment:100:active:test",
        )
        .count()
    )

    assert first_created is True
    assert second_created is False
    assert first_notification.id == second_notification.id
    assert total == 1

def test_course_event_targets_active_students_onlyMB(
    db_session,
):

    instructor = create_notification_event_userMB(
        db_session,
        "event_course_instructor",
    )

    active_student_one = create_notification_event_userMB(
        db_session,
        "event_active_student_one",
    )

    active_student_two = create_notification_event_userMB(
        db_session,
        "event_active_student_two",
    )

    pending_student = create_notification_event_userMB(
        db_session,
        "event_pending_student",
    )

    course = CourseModelMB(
        title="Notification Event Course",
        slug="notification-event-course",
        description="Course used for notification event tests.",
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
            student_id=active_student_one.id,
            course_id=course.id,
            status="active",
        ),
        EnrollmentModelMB(
            student_id=active_student_two.id,
            course_id=course.id,
            status="active",
        ),
        EnrollmentModelMB(
            student_id=pending_student.id,
            course_id=course.id,
            status="pending",
        ),
    ])

    db_session.flush()

    service = LMSNotificationEventServiceMB(
        db_session
    )

    events = service.create_course_eventMB(
        course_id=course.id,
        title="New assignment",
        message="A new assignment is available.",
        notification_type="assignment_published",
        related_resource_type="course",
        related_resource_id=course.id,
        event_key="assignment:100:published",
    )

    assert len(events) == 2
    assert all(is_new for _, is_new in events)

    recipient_ids = {
        notification.user_id
        for notification, _ in events
    }

    assert recipient_ids == {
        active_student_one.id,
        active_student_two.id,
    }

def test_course_event_does_not_duplicate_existing_notificationsMB(
    db_session,
):

    instructor = create_notification_event_userMB(
        db_session,
        "event_duplicate_instructor",
    )

    student = create_notification_event_userMB(
        db_session,
        "event_duplicate_student",
    )

    course = CourseModelMB(
        title="Duplicate Event Course",
        slug="duplicate-event-course",
        description="Course used for duplicate event tests.",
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

    db_session.add(
        EnrollmentModelMB(
            student_id=student.id,
            course_id=course.id,
            status="active",
        )
    )

    db_session.flush()

    service = LMSNotificationEventServiceMB(
        db_session
    )

    first_events = service.create_course_eventMB(
        course_id=course.id,
        title="Announcement",
        message="A new announcement is available.",
        notification_type="course_announcement",
        related_resource_type="course",
        related_resource_id=course.id,
        event_key="announcement:100:published",
    )

    second_events = service.create_course_eventMB(
        course_id=course.id,
        title="Announcement",
        message="A new announcement is available.",
        notification_type="course_announcement",
        related_resource_type="course",
        related_resource_id=course.id,
        event_key="announcement:100:published",
    )

    assert len(first_events) == 1
    assert first_events[0][1] is True

    assert len(second_events) == 1
    assert second_events[0][1] is False

def test_only_new_notifications_are_sent_by_emailMB(
    db_session,
    monkeypatch,
):

    user = create_notification_event_userMB(
        db_session,
        "event_email_user",
    )

    sent_notification_ids = []

    def fake_send_notification_emailMB(
        self,
        notification_id: int,
    ):

        sent_notification_ids.append(
            notification_id
        )

        return True

    monkeypatch.setattr(
        NotificationServiceMB,
        "send_notification_emailMB",
        fake_send_notification_emailMB,
    )

    service = LMSNotificationEventServiceMB(
        db_session
    )

    first_event = service.create_user_eventMB(
        user_id=user.id,
        title="Test notification",
        message="Test email notification.",
        notification_type="system",
        related_resource_type="system",
        related_resource_id=1,
        event_key="system:event:email:test",
    )

    duplicate_event = service.create_user_eventMB(
        user_id=user.id,
        title="Test notification",
        message="Test email notification.",
        notification_type="system",
        related_resource_type="system",
        related_resource_id=1,
        event_key="system:event:email:test",
    )

    service.send_created_notification_emailsMB([
        first_event,
        duplicate_event,
    ])

    assert sent_notification_ids == [
        first_event[0].id,
    ]