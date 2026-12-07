from app_resource.main import app

def test_enrollment_api_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = {
        "/api/v1/courses/{course_id}/enroll": {"post"},
        "/api/v1/enrollments/me": {"get"},
        "/api/v1/enrollments/me/{course_id}": {"get"},
        "/api/v1/courses/{course_id}/students": {"get"},
        "/api/v1/courses/{course_id}/enrollments": {"get"},
        "/api/v1/enrollments/{enrollment_id}/cancel": {"post"},
        "/api/v1/enrollments/{enrollment_id}/status": {"patch"},
        "/api/v1/courses/{course_id}/enrollment-statistics": {"get"},
    }

    for path, methods in expected_routes.items():

        assert path in paths
        assert methods.issubset(set(paths[path].keys()))

def test_student_enrollment_list_requires_authenticationMB(client):

    response = client.get(
        "/api/v1/enrollments/me"
    )

    assert response.status_code in (401, 403)