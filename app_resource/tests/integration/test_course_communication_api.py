
from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
)
from app_resource.main import app
from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.user import UserModelMB
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


def test_course_communication_workflow_apiMB(
    client,
    db_session,
    monkeypatch,
):

    instructor = UserModelMB(
        username="communicationapiinstructor",
        email="communicationapiinstructor@example.com",
        hashed_password=None,
        first_name="Communication",
        last_name="Instructor",
        is_active=True,
        is_verified=True,
    )

    student = UserModelMB(
        username="communicationapistudent",
        email="communicationapistudent@example.com",
        hashed_password=None,
        first_name="Communication",
        last_name="Student",
        is_active=True,
        is_verified=True,
    )

    db_session.add_all([
        instructor,
        student,
    ])

    db_session.flush()

    course = CourseModelMB(
        title="Communication API Course",
        slug="communication-api-course",
        description="Course for communication API tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="published",
        visibility="private",
        created_by=instructor.id,
    )

    db_session.add(course)
    db_session.flush()

    enrollment = EnrollmentModelMB(
        student_id=student.id,
        course_id=course.id,
        status="active",
    )

    db_session.add(enrollment)
    db_session.flush()

    active_user = {
        "user": instructor,
    }

    previous_override = app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: active_user["user"]

    student_permissions = {
        "announcement.read",
        "discussion.create",
        "discussion.read",
        "discussion_reply.create",
    }

    def check_user_permissionMB(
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
            and scope_type == "course"
            and scope_id == course.id
            and permission_code in student_permissions
        )

    def check_user_roleMB(
        self,
        user_id,
        role_code,
        scope_type="system",
        scope_id=None,
    ):

        return (
            user_id == instructor.id
            and role_code == "instructor"
            and scope_type == "course"
            and scope_id == course.id
        )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        check_user_permissionMB,
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_roleMB",
        check_user_roleMB,
    )

    try:

        announcement_response = client.post(
            f"/api/v1/courses/{course.id}/announcements",
            json={
                "title": "Welcome Announcement",
                "content": "Welcome to the course communication area.",
            },
        )

        assert announcement_response.status_code == 201

        announcement_data = announcement_response.json()

        assert announcement_data["is_published"] is False

        announcement_id = announcement_data["id"]

        publish_response = client.post(
            f"/api/v1/announcements/{announcement_id}/publish"
        )

        assert publish_response.status_code == 200
        assert publish_response.json()["is_published"] is True

        active_user["user"] = student

        announcements_response = client.get(
            f"/api/v1/courses/{course.id}/announcements"
        )

        assert announcements_response.status_code == 200

        announcements_data = announcements_response.json()

        assert announcements_data["total"] == 1
        assert announcements_data["items"][0]["id"] == announcement_id

        discussion_response = client.post(
            f"/api/v1/courses/{course.id}/discussions",
            json={
                "title": "Student Question",
                "content": "I need clarification about this lesson.",
                "lesson_id": None,
            },
        )

        assert discussion_response.status_code == 201

        thread_data = discussion_response.json()
        thread_id = thread_data["id"]

        reply_response = client.post(
            f"/api/v1/discussions/{thread_id}/replies",
            json={
                "content": "Here is my question.",
                "parent_reply_id": None,
            },
        )

        assert reply_response.status_code == 201

        reply_data = reply_response.json()

        assert reply_data["thread_id"] == thread_id
        assert reply_data["created_by"] == student.id

        details_response = client.get(
            f"/api/v1/discussions/{thread_id}"
        )

        assert details_response.status_code == 200

        details_data = details_response.json()

        assert details_data["thread"]["id"] == thread_id
        assert details_data["replies"]["total"] == 1

    finally:

        if previous_override is None:

            app.dependency_overrides.pop(
                get_current_authenticated_userMB,
                None,
            )

        else:

            app.dependency_overrides[
                get_current_authenticated_userMB
            ] = previous_override
