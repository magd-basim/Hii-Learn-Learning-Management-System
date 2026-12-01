def test_user_registration(client):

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
    assert response.json()["username"] == "student01"
    assert "hashed_password" not in response.json()


def test_duplicate_email_registration(client):

    user_data = {
        "username": "student01",
        "email": "student01@example.com",
        "password": "StrongPassword123!",
        "first_name": "Ahmed",
        "last_name": "Ali"
    }

    client.post("/api/v1/auth/register", json=user_data)

    user_data["username"] = "student02"

    response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert response.status_code == 409


def test_duplicate_username_registration(client):

    user_data = {
        "username": "student01",
        "email": "student01@example.com",
        "password": "StrongPassword123!",
        "first_name": "Ahmed",
        "last_name": "Ali"
    }

    client.post("/api/v1/auth/register", json=user_data)

    user_data["email"] = "student02@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert response.status_code == 409
