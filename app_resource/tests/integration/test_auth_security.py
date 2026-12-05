def register_security_test_user(client, mark_user_verifiedMB):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "securitystudent",
            "email": "securitystudent@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB("securitystudent@example.com")

    return response


def login_security_test_user(client, password="StrongPassword123!"):

    return client.post(
        "/api/v1/auth/login",
        json={
            "email": "securitystudent@example.com",
            "password": password,
        },
    )


def test_login_locks_account_after_five_failed_attempts(client, mark_user_verifiedMB):

    register_security_test_user(client, mark_user_verifiedMB)

    for attempt in range(5):

        response = login_security_test_user(
            client,
            password="WrongPassword123!",
        )

        assert response.status_code == 401

    correct_password_response = login_security_test_user(client)

    assert correct_password_response.status_code == 401


def test_login_rejects_locked_account(client, mark_user_verifiedMB):

    register_security_test_user(client, mark_user_verifiedMB)

    for attempt in range(5):

        login_security_test_user(
            client,
            password="WrongPassword123!",
        )

    response = login_security_test_user(client)

    assert response.status_code == 401


def test_login_request_with_invalid_email(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "invalid-email",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 422


def test_login_request_with_missing_password(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "securitystudent@example.com",
        },
    )

    assert response.status_code == 422


def test_refresh_endpoint_rejects_access_token(client, mark_user_verifiedMB):

    register_security_test_user(client, mark_user_verifiedMB)

    login_response = login_security_test_user(client)

    access_token = login_response.json()["access_token"]

    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": access_token,
        },
    )

    assert response.status_code == 401


def test_logout_endpoint_rejects_invalid_refresh_token(client):

    response = client.post(
        "/api/v1/auth/logout",
        json={
            "refresh_token": "invalid-refresh-token-" + "x" * 30,
        },
    )

    assert response.status_code == 401


def test_logout_all_requires_authentication(client):

    response = client.post("/api/v1/auth/logout-all")

    assert response.status_code == 401