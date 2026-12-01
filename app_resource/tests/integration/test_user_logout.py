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


def test_successful_logout(client):

    tokens = create_login_session(client)

    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": tokens["refresh_token"]}
    )

    assert response.status_code == 200


def test_refresh_after_logout(client):

    tokens = create_login_session(client)

    client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": tokens["refresh_token"]}
    )

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]}
    )

    assert response.status_code == 401


def test_logout_all_sessions(client):

    tokens = create_login_session(client)

    response = client.post(
        "/api/v1/auth/logout-all",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        }
    )

    assert response.status_code == 200

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]}
    )

    assert refresh_response.status_code == 401
