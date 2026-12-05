def create_authenticated_user(client, mark_user_verifiedMB):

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

    mark_user_verifiedMB("student01@example.com")

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "student01@example.com",
            "password": "StrongPassword123!"
        }
    )

    return login.json()["access_token"]


def test_get_current_user(client, mark_user_verifiedMB):

    token = create_authenticated_user(client, mark_user_verifiedMB)

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "student01@example.com"


def test_update_current_user(client, mark_user_verifiedMB):

    token = create_authenticated_user(client, mark_user_verifiedMB)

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


def test_update_user_profile(client, mark_user_verifiedMB):

    token = create_authenticated_user(client, mark_user_verifiedMB)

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


def test_get_user_by_id(client, mark_user_verifiedMB):

    token = create_authenticated_user(client, mark_user_verifiedMB)

    current_user_response = client.get(
        "/api/v1/users/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    user_id = current_user_response.json()["id"]

    response = client.get(
        f"/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_get_user_by_id_without_authentication(client):

    response = client.get("/api/v1/users/1")

    assert response.status_code == 401


def test_update_current_user_with_invalid_data(client, mark_user_verifiedMB):

    token = create_authenticated_user(client, mark_user_verifiedMB)

    response = client.put(
        "/api/v1/users/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
        json={
            "first_name": "",
        },
    )

    assert response.status_code == 422