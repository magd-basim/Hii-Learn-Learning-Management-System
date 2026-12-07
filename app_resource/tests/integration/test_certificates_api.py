from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.main import app
from app_resource.models.user import UserModelMB

def test_public_certificate_verification_with_unknown_codeMB(
    client,
):

    response = client.get(
        "/api/v1/certificates/verify/unknown-certificate-code"
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data == {
        "is_valid": False,
        "certificate_number": None,
        "course_title": None,
        "student_name": None,
        "issued_at": None,
        "status": None,
    }

def test_student_can_get_own_certificatesMB(
    client,
    db_session,
):

    student = UserModelMB(
        username="certificateapistudent",
        email="certificateapistudent@example.com",
        hashed_password=None,
        first_name="Certificate",
        last_name="Student",
        is_active=True,
        is_verified=True,
    )

    db_session.add(student)
    db_session.flush()

    previous_override = app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: student

    try:

        response = client.get(
            "/api/v1/certificates/me"
        )

        assert response.status_code == 200
        assert response.json() == []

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