def test_api_root(client):

    response = client.get("/")

    assert response.status_code == 200


def test_api_health(client):

    response = client.get("/api/v1/health/")

    assert response.status_code == 200


def test_openapi_documentation(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    data = response.json()

    expected_paths = [
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/refresh",
        "/api/v1/auth/logout",
        "/api/v1/auth/logout-all",
        "/api/v1/users/me",
        "/api/v1/auth/email-verification/send",
        "/api/v1/auth/email-verification/confirm",
        "/api/v1/auth/email-verification/resend",
        "/api/v1/auth/password/forgot",
        "/api/v1/auth/password/reset",
        "/api/v1/auth/password/change",
    ]

    for path in expected_paths:

        assert path in data["paths"]


def test_cors_preflight(client):

    response = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type"
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:5173"
    )
