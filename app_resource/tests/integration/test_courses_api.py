from app_resource.main import app

def test_courses_api_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = {
        "/api/v1/courses": {"post"},
        "/api/v1/courses/catalog": {"get"},
        "/api/v1/courses/mine": {"get"},
        "/api/v1/courses/public/{slug}": {"get"},
        "/api/v1/courses/{course_id}": {"get", "put", "delete"},
        "/api/v1/courses/{course_id}/status": {"patch"},
        "/api/v1/courses/{course_id}/archive": {"post"},
        "/api/v1/courses/{course_id}/instructors": {"post", "get"},
        "/api/v1/courses/{course_id}/instructors/{user_id}": {"delete"},
    }

    for path, methods in expected_routes.items():

        assert path in paths
        assert methods.issubset(set(paths[path].keys()))

def test_course_creation_requires_authenticationMB(client):

    response = client.post(
        "/api/v1/courses",
        json={
            "title": "Authentication Test Course",
            "description": "A course request without authentication.",
            "level": "beginner",
            "language": "en",
            "price": "0.00",
            "is_free": True,
            "visibility": "public",
        },
    )

    assert response.status_code in (401, 403)