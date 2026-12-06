
import pytest

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.user import UserModelMB
from app_resource.schemas.course_communication import (
    AnnouncementCreateSchemaMB,
    AnnouncementUpdateSchemaMB,
    DiscussionReplyCreateSchemaMB,
    DiscussionReplyUpdateSchemaMB,
    DiscussionThreadCreateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.course_communication_service import (
    AnnouncementServiceMB,
    DiscussionServiceMB,
)


def create_communication_userMB(
    db_session,
    username: str,
):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password=None,
        first_name="Communication",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_communication_courseMB(
    db_session,
    created_by: int,
):

    course = CourseModelMB(
        title="Communication Test Course",
        slug=f"communication-test-{created_by}",
        description="Course for communication service tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="published",
        visibility="private",
        created_by=created_by,
    )

    db_session.add(course)
    db_session.flush()

    return course


def create_communication_enrollmentMB(
    db_session,
    student_id: int,
    course_id: int,
):

    enrollment = EnrollmentModelMB(
        student_id=student_id,
        course_id=course_id,
        status="active",
    )

    db_session.add(enrollment)
    db_session.flush()

    return enrollment


def allow_communication_permissionsMB(
    monkeypatch,
    allowed_user_id: int,
    allowed_permissions: set[str],
):

    def check_permissionMB(
        self,
        user_id,
        permission_code,
        scope_type="system",
        scope_id=None,
    ):

        return (
            user_id == allowed_user_id
            and permission_code in allowed_permissions
        )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        check_permissionMB,
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_roleMB",
        lambda self, user_id, role_code, scope_type="system", scope_id=None: False,
    )


def test_create_and_publish_announcementMB(
    db_session,
    monkeypatch,
):

    instructor = create_communication_userMB(
        db_session,
        "announcementinstructor",
    )

    course = create_communication_courseMB(
        db_session,
        instructor.id,
    )

    allow_communication_permissionsMB(
        monkeypatch,
        instructor.id,
        {
            "announcement.create",
            "announcement.publish",
            "announcement.read",
            "announcement.update",
            "announcement.delete",
        },
    )

    service = AnnouncementServiceMB(db_session)

    announcement = service.create_course_announcementMB(
        course_id=course.id,
        announcement_data=AnnouncementCreateSchemaMB(
            title="Course Announcement",
            content="Important course information.",
        ),
        created_by=instructor.id,
    )

    assert announcement.id is not None
    assert announcement.is_published is False
    assert announcement.published_at is None

    published_announcement = (
        service.publish_course_announcementMB(
            announcement_id=announcement.id,
            requesting_user_id=instructor.id,
        )
    )

    assert published_announcement.is_published is True
    assert published_announcement.published_at is not None


def test_student_only_receives_published_announcementsMB(
    db_session,
    monkeypatch,
):

    instructor = create_communication_userMB(
        db_session,
        "announcementowner",
    )

    student = create_communication_userMB(
        db_session,
        "announcementstudent",
    )

    course = create_communication_courseMB(
        db_session,
        instructor.id,
    )

    create_communication_enrollmentMB(
        db_session,
        student.id,
        course.id,
    )

    draft = AnnouncementServiceMB(db_session).announcement_repository.create_announcementMB({
        "course_id": course.id,
        "created_by": instructor.id,
        "title": "Draft Announcement",
        "content": "This announcement is not published.",
        "is_published": False,
        "published_at": None,
    })

    published = AnnouncementServiceMB(db_session).announcement_repository.create_announcementMB({
        "course_id": course.id,
        "created_by": instructor.id,
        "title": "Published Announcement",
        "content": "This announcement is visible to students.",
        "is_published": True,
    })

    db_session.commit()

    allow_communication_permissionsMB(
        monkeypatch,
        student.id,
        set(),
    )

    service = AnnouncementServiceMB(db_session)

    result = service.get_course_announcementsMB(
        course_id=course.id,
        requesting_user_id=student.id,
    )

    returned_ids = {
        item.id
        for item in result["items"]
    }

    assert published.id in returned_ids
    assert draft.id not in returned_ids


def test_unauthorized_user_cannot_update_announcementMB(
    db_session,
    monkeypatch,
):

    instructor = create_communication_userMB(
        db_session,
        "announcementcreator",
    )

    student = create_communication_userMB(
        db_session,
        "announcementunauthorized",
    )

    course = create_communication_courseMB(
        db_session,
        instructor.id,
    )

    announcement_service = AnnouncementServiceMB(db_session)

    announcement = announcement_service.announcement_repository.create_announcementMB({
        "course_id": course.id,
        "created_by": instructor.id,
        "title": "Protected Announcement",
        "content": "This announcement cannot be modified by students.",
        "is_published": False,
        "published_at": None,
    })

    db_session.commit()

    allow_communication_permissionsMB(
        monkeypatch,
        student.id,
        set(),
    )

    service = AnnouncementServiceMB(db_session)

    with pytest.raises(PermissionDeniedErrorMB):

        service.update_course_announcementMB(
            announcement_id=announcement.id,
            update_data=AnnouncementUpdateSchemaMB(
                title="Unauthorized Update",
            ),
            requesting_user_id=student.id,
        )


def test_enrolled_student_can_create_discussion_and_replyMB(
    db_session,
    monkeypatch,
):

    student = create_communication_userMB(
        db_session,
        "discussionstudent",
    )

    course = create_communication_courseMB(
        db_session,
        student.id,
    )

    create_communication_enrollmentMB(
        db_session,
        student.id,
        course.id,
    )

    allow_communication_permissionsMB(
        monkeypatch,
        student.id,
        {
            "discussion.create",
            "discussion.read",
            "discussion_reply.create",
        },
    )

    service = DiscussionServiceMB(db_session)

    thread = service.create_discussion_threadMB(
        course_id=course.id,
        thread_data=DiscussionThreadCreateSchemaMB(
            title="Student Discussion",
            content="I have a question about this course.",
        ),
        created_by=student.id,
    )

    assert thread.id is not None
    assert thread.status == "open"

    reply = service.create_discussion_replyMB(
        thread_id=thread.id,
        reply_data=DiscussionReplyCreateSchemaMB(
            content="This is my first reply.",
        ),
        created_by=student.id,
    )

    assert reply.id is not None
    assert reply.thread_id == thread.id
    assert reply.created_by == student.id


def test_non_enrolled_student_cannot_access_discussionsMB(
    db_session,
    monkeypatch,
):

    instructor = create_communication_userMB(
        db_session,
        "discussionowner",
    )

    student = create_communication_userMB(
        db_session,
        "discussionoutsider",
    )

    course = create_communication_courseMB(
        db_session,
        instructor.id,
    )

    allow_communication_permissionsMB(
        monkeypatch,
        student.id,
        {
            "discussion.read",
            "discussion.create",
            "discussion_reply.create",
        },
    )

    service = DiscussionServiceMB(db_session)

    with pytest.raises(PermissionDeniedErrorMB):

        service.validate_discussion_accessMB(
            course_id=course.id,
            user_id=student.id,
            require_enrollment=True,
        )


def test_reply_must_belong_to_same_threadMB(
    db_session,
    monkeypatch,
):

    student = create_communication_userMB(
        db_session,
        "replystudent",
    )

    course = create_communication_courseMB(
        db_session,
        student.id,
    )

    create_communication_enrollmentMB(
        db_session,
        student.id,
        course.id,
    )

    allow_communication_permissionsMB(
        monkeypatch,
        student.id,
        {
            "discussion.create",
            "discussion.read",
            "discussion_reply.create",
        },
    )

    service = DiscussionServiceMB(db_session)

    first_thread = service.create_discussion_threadMB(
        course.id,
        DiscussionThreadCreateSchemaMB(
            title="First Discussion",
            content="First discussion content.",
        ),
        student.id,
    )

    second_thread = service.create_discussion_threadMB(
        course.id,
        DiscussionThreadCreateSchemaMB(
            title="Second Discussion",
            content="Second discussion content.",
        ),
        student.id,
    )

    first_reply = service.create_discussion_replyMB(
        first_thread.id,
        DiscussionReplyCreateSchemaMB(
            content="Reply in the first discussion.",
        ),
        student.id,
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        service.create_discussion_replyMB(
            second_thread.id,
            DiscussionReplyCreateSchemaMB(
                content="Invalid cross-thread reply.",
                parent_reply_id=first_reply.id,
            ),
            student.id,
        )


def test_closed_discussion_rejects_new_repliesMB(
    db_session,
    monkeypatch,
):

    instructor = create_communication_userMB(
        db_session,
        "closedthreadinstructor",
    )

    student = create_communication_userMB(
        db_session,
        "closedthreadstudent",
    )

    course = create_communication_courseMB(
        db_session,
        instructor.id,
    )

    create_communication_enrollmentMB(
        db_session,
        student.id,
        course.id,
    )

    def check_permissionMB(
        self,
        user_id,
        permission_code,
        scope_type="system",
        scope_id=None,
    ):

        if user_id == instructor.id:
            return True

        return (
            user_id == student.id
            and permission_code in {
                "discussion.create",
                "discussion.read",
                "discussion_reply.create",
            }
        )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        check_permissionMB,
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_roleMB",
        lambda self, user_id, role_code, scope_type="system", scope_id=None: (
            user_id == instructor.id
            and role_code == "instructor"
        ),
    )

    service = DiscussionServiceMB(db_session)

    thread = service.create_discussion_threadMB(
        course.id,
        DiscussionThreadCreateSchemaMB(
            title="Thread to Close",
            content="This thread will be closed.",
        ),
        student.id,
    )

    service.close_discussion_threadMB(
        thread.id,
        instructor.id,
    )

    with pytest.raises(PermissionDeniedErrorMB):

        service.create_discussion_replyMB(
            thread.id,
            DiscussionReplyCreateSchemaMB(
                content="This reply must be rejected.",
            ),
            student.id,
        )


def test_student_cannot_edit_another_students_replyMB(
    db_session,
    monkeypatch,
):

    first_student = create_communication_userMB(
        db_session,
        "replyowner",
    )

    second_student = create_communication_userMB(
        db_session,
        "replyeditor",
    )

    course = create_communication_courseMB(
        db_session,
        first_student.id,
    )

    create_communication_enrollmentMB(
        db_session,
        first_student.id,
        course.id,
    )

    create_communication_enrollmentMB(
        db_session,
        second_student.id,
        course.id,
    )

    def check_permissionMB(
        self,
        user_id,
        permission_code,
        scope_type="system",
        scope_id=None,
    ):

        return (
            permission_code in {
                "discussion.create",
                "discussion.read",
                "discussion_reply.create",
            }
        )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        check_permissionMB,
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_roleMB",
        lambda self, user_id, role_code, scope_type="system", scope_id=None: False,
    )

    service = DiscussionServiceMB(db_session)

    thread = service.create_discussion_threadMB(
        course.id,
        DiscussionThreadCreateSchemaMB(
            title="Reply Ownership",
            content="Testing reply ownership.",
        ),
        first_student.id,
    )

    reply = service.create_discussion_replyMB(
        thread.id,
        DiscussionReplyCreateSchemaMB(
            content="Original reply.",
        ),
        first_student.id,
    )

    with pytest.raises(PermissionDeniedErrorMB):

        service.update_discussion_replyMB(
            reply_id=reply.id,
            update_data=DiscussionReplyUpdateSchemaMB(
                content="Unauthorized edit.",
            ),
            requesting_user_id=second_student.id,
        )
