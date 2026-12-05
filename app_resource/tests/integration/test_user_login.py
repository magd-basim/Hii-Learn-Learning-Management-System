def register_test_user(client, mark_user_verifiedMB):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "student01",
            "email": "student01@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali"
        }
    )

    assert response.status_code == 201

    mark_user_verifiedMB("student01@example.com")

    return response


def test_successful_login(client, mark_user_verifiedMB):

    register_test_user(client, mark_user_verifiedMB)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


def test_wrong_password(client, mark_user_verifiedMB):

    register_test_user(client, mark_user_verifiedMB)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_nonexistent_user_login(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 401


def register_test_user_without_verification(client):
    return client.post(
        "/api/v1/auth/register",
        json={
            "username": "unverified_user",
            "email": "unverified@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali",
        },
    )


def test_unverified_user_cannot_login(client):
    registration = register_test_user_without_verification(client)
    assert registration.status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unverified@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.status_code == 401
    assert "message" in response.json()