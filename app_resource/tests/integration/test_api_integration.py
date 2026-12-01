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

    assert "/api/v1/auth/register" in data["paths"]
    assert "/api/v1/auth/login" in data["paths"]
    assert "/api/v1/auth/refresh" in data["paths"]
    assert "/api/v1/users/me" in data["paths"]
    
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
