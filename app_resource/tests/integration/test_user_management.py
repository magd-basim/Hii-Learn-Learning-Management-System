
def create_authenticated_user(client):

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

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "StrongPassword123!"
        }
    )

    return login.json()["access_token"]


def test_get_current_user(client):

    token = create_authenticated_user(client)

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "student01@example.com"


def test_update_current_user(client):

    token = create_authenticated_user(client)

    response = client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "first_name": "Mohammed",
            "last_name": "Hassan"
        }
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Mohammed"


def test_update_user_profile(client):

    token = create_authenticated_user(client)

    response = client.put(
        "/api/v1/users/me/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "phone_number": "+967700000000",
            "bio": "Learning platform user"
        }
    )

    assert response.status_code == 200
    assert response.json()["phone_number"] == "+967700000000"


def test_get_user_without_token(client):

    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
