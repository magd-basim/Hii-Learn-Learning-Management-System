from app_resource.core.security import decode_access_tokenMB


def register_test_userMB(client, mark_user_verifiedMB):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "device_student",
            "email": "device_student@example.com",
            "password": "StrongPassword123!",
            "first_name": "Device",
            "last_name": "Student",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB(
        "device_student@example.com"
    )


def login_test_userMB(client):

    return client.post(
        "/api/v1/auth/login",
        json={
            "email": "device_student@example.com",
            "password": "StrongPassword123!",
        },
    )


def auth_headersMB(access_token):

    return {
        "Authorization": f"Bearer {access_token}"
    }


def test_session_response_contains_device_informationMB(
    client,
    mark_user_verifiedMB,
):

    register_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_test_userMB(client)

    assert login_response.status_code == 200

    tokens = login_response.json()

    response = client.get(
        "/api/v1/auth/sessions",
        headers=auth_headersMB(tokens["access_token"]),
    )

    assert response.status_code == 200

    sessions = response.json()

    assert len(sessions) == 1

    session = sessions[0]

    assert "device_type" in session
    assert "user_agent" in session
    assert session["device_type"] is not None
    assert session["user_agent"] is not None


def test_revoke_other_sessions_keeps_current_sessionMB(
    client,
    mark_user_verifiedMB,
):

    register_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    first_login = login_test_userMB(client)
    second_login = login_test_userMB(client)

    assert first_login.status_code == 200
    assert second_login.status_code == 200

    first_tokens = first_login.json()
    second_tokens = second_login.json()

    first_session_key = decode_access_tokenMB(
        first_tokens["access_token"]
    )["sid"]

    second_session_key = decode_access_tokenMB(
        second_tokens["access_token"]
    )["sid"]

    assert first_session_key != second_session_key

    revoke_response = client.post(
        "/api/v1/auth/sessions/revoke-others",
        headers=auth_headersMB(
            second_tokens["access_token"]
        ),
    )

    assert revoke_response.status_code == 200
    assert revoke_response.json()["revoked_count"] == 1

    first_session_response = client.get(
        "/api/v1/auth/sessions",
        headers=auth_headersMB(
            first_tokens["access_token"]
        ),
    )

    second_session_response = client.get(
        "/api/v1/auth/sessions",
        headers=auth_headersMB(
            second_tokens["access_token"]
        ),
    )

    assert first_session_response.status_code == 401
    assert second_session_response.status_code == 200

    active_sessions = second_session_response.json()

    assert len(active_sessions) == 1
    assert active_sessions[0]["session_key"] == second_session_key