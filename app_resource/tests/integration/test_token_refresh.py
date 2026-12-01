
def create_login_session(client):

    client.post(
        "/api/v1/auth/register",
        json={
            "username": "student01",
            "email": "student01@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali"
        }
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "StrongPassword123!"
        }
    )

    return response.json()


def test_successful_token_refresh(client):

    tokens = create_login_session(client)

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    assert response.status_code == 200

    new_tokens = response.json()

    assert new_tokens["access_token"] != tokens["access_token"]
    assert new_tokens["refresh_token"] != tokens["refresh_token"]


def test_old_refresh_token_reuse(client):

    tokens = create_login_session(client)

    client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"]
        }
    )

    assert response.status_code == 401


def test_invalid_refresh_token(client):

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": "invalid.token.value"
        }
    )

    assert response.status_code == 401
