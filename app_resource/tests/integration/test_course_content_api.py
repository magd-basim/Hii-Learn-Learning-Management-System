
import pytest

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.main import app
from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
)
from app_resource.models.user import UserModelMB
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


@pytest.fixture
def api_content_userMB(db_session):

    user = UserModelMB(
        username="contentapiuser",
        email="contentapiuser@example.com",
        hashed_password=None,
        first_name="Content",
        last_name="API",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def api_content_courseMB(
    db_session,
    api_content_userMB,
):

    course = CourseModelMB(
        title="Content API Course",
        slug="content-api-course",
        description="Course for content API integration tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="draft",
        visibility="public",
        created_by=api_content_userMB.id,
    )

    db_session.add(course)
    db_session.flush()

    return course


@pytest.fixture
def authenticated_content_clientMB(
    client,
    api_content_userMB,
    monkeypatch,
):

    previous_override = app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: api_content_userMB

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        lambda self, user_id, permission_code, scope_type="system", scope_id=None: True,
    )

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_roleMB",
        lambda self, user_id, role_code, scope_type="system", scope_id=None: False,
    )

    yield client

    if previous_override is None:

        app.dependency_overrides.pop(
            get_current_authenticated_userMB,
            None,
        )

    else:

        app.dependency_overrides[
            get_current_authenticated_userMB
        ] = previous_override


def test_create_course_section_apiMB(
    authenticated_content_clientMB,
    api_content_courseMB,
):

    response = authenticated_content_clientMB.post(
        f"/api/v1/courses/{api_content_courseMB.id}/sections",
        json={
            "title": "Introduction",
            "description": "Introduction to the course",
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["course_id"] == api_content_courseMB.id
    assert response_data["title"] == "Introduction"
    assert response_data["position"] == 1


def test_create_lesson_apiMB(
    authenticated_content_clientMB,
    api_content_courseMB,
    db_session,
):

    section = CourseSectionModelMB(
        course_id=api_content_courseMB.id,
        title="API Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    response = authenticated_content_clientMB.post(
        f"/api/v1/sections/{section.id}/lessons",
        json={
            "title": "Introduction to APIs",
            "content": "This lesson introduces REST APIs.",
            "content_type": "text",
            "duration_minutes": 15,
            "is_preview": True,
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["section_id"] == section.id
    assert response_data["title"] == "Introduction to APIs"
    assert response_data["is_published"] is False


def test_update_section_apiMB(
    authenticated_content_clientMB,
    api_content_courseMB,
    db_session,
):

    section = CourseSectionModelMB(
        course_id=api_content_courseMB.id,
        title="Old Section",
        position=1,
        is_published=False,
    )

    db_session.add(section)
    db_session.flush()

    response = authenticated_content_clientMB.put(
        f"/api/v1/sections/{section.id}",
        json={
            "title": "Updated Section",
            "description": "Updated section description",
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Section"


def test_reject_invalid_lesson_duration_apiMB(
    authenticated_content_clientMB,
    api_content_courseMB,
    db_session,
):

    section = CourseSectionModelMB(
        course_id=api_content_courseMB.id,
        title="Validation Section",
        position=1,
        is_published=True,
    )

    db_session.add(section)
    db_session.flush()

    response = authenticated_content_clientMB.post(
        f"/api/v1/sections/{section.id}/lessons",
        json={
            "title": "Invalid Duration Lesson",
            "content": "Lesson content",
            "content_type": "text",
            "duration_minutes": -5,
        },
    )

    assert response.status_code == 422


def test_reject_invalid_section_id_apiMB(
    authenticated_content_clientMB,
):

    response = authenticated_content_clientMB.post(
        "/api/v1/sections/999999/lessons",
        json={
            "title": "Lesson for missing section",
            "content": "Lesson content",
            "content_type": "text",
        },
    )

    assert response.status_code == 404
