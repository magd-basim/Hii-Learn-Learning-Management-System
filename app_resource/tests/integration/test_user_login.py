
def register_test_user(client):

    return client.post(
        "/api/v1/auth/register",
        json={
            "username": "student01",
            "email": "student01@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali"
        }
    )


def test_successful_login(client):

    register_test_user(client)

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


def test_wrong_password(client):

    register_test_user(client)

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
