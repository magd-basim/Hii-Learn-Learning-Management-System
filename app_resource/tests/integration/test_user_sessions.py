from app_resource.core.security import decode_access_tokenMB


def register_session_test_userMB(
    client,
    mark_user_verifiedMB,
):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "sessionstudent",
            "email": "sessionstudent@example.com",
            "password": "StrongPassword123!",
            "first_name": "Test",
            "last_name": "Student",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB(
        "sessionstudent@example.com"
    )


def login_session_test_userMB(client):

    return client.post(
        "/api/v1/auth/login",
        json={
            "email": "sessionstudent@example.com",
            "password": "StrongPassword123!",
        },
    )


def get_authorization_headersMB(access_token: str):

    return {
        "Authorization": f"Bearer {access_token}"
    }


def test_login_creates_user_sessionMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    assert login_response.status_code == 200

    tokens = login_response.json()

    assert "access_token" in tokens
    assert "refresh_token" in tokens

    access_payload = decode_access_tokenMB(
        tokens["access_token"]
    )

    assert access_payload.get("sid")

    sessions_response = client.get(
        "/api/v1/auth/sessions",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert sessions_response.status_code == 200

    sessions = sessions_response.json()

    assert len(sessions) == 1
    assert sessions[0]["session_key"] == access_payload["sid"]


def test_refresh_token_keeps_same_sessionMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    tokens = login_response.json()

    original_access_payload = decode_access_tokenMB(
        tokens["access_token"]
    )

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert refresh_response.status_code == 200

    refreshed_tokens = refresh_response.json()

    refreshed_access_payload = decode_access_tokenMB(
        refreshed_tokens["access_token"]
    )

    assert (
        refreshed_access_payload["sid"]
        == original_access_payload["sid"]
    )

    assert (
        refreshed_tokens["refresh_token"]
        != tokens["refresh_token"]
    )


def test_revoking_session_invalidates_access_and_refresh_tokensMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    tokens = login_response.json()

    access_payload = decode_access_tokenMB(
        tokens["access_token"]
    )

    session_key = access_payload["sid"]

    revoke_response = client.delete(
        f"/api/v1/auth/sessions/{session_key}",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert revoke_response.status_code == 200

    access_response = client.get(
        "/api/v1/auth/sessions",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert access_response.status_code == 401

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert refresh_response.status_code == 401


def test_logout_revokes_entire_sessionMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    tokens = login_response.json()

    logout_response = client.post(
        "/api/v1/auth/logout",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert logout_response.status_code == 200

    access_response = client.get(
        "/api/v1/auth/sessions",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert access_response.status_code == 401


def test_reusing_rotated_refresh_token_revokes_token_familyMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    original_tokens = login_response.json()

    first_refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": original_tokens["refresh_token"],
        },
    )

    assert first_refresh_response.status_code == 200

    rotated_tokens = first_refresh_response.json()

    reuse_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": original_tokens["refresh_token"],
        },
    )

    assert reuse_response.status_code == 401

    rotated_access_response = client.get(
        "/api/v1/auth/sessions",
        headers=get_authorization_headersMB(
            rotated_tokens["access_token"]
        ),
    )

    assert rotated_access_response.status_code == 401


def test_user_cannot_revoke_another_user_sessionMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    login_response = login_session_test_userMB(client)

    tokens = login_response.json()

    access_payload = decode_access_tokenMB(
        tokens["access_token"]
    )

    response = client.delete(
        "/api/v1/auth/sessions/00000000-0000-0000-0000-000000000000",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert response.status_code == 404

    sessions_response = client.get(
        "/api/v1/auth/sessions",
        headers=get_authorization_headersMB(
            tokens["access_token"]
        ),
    )

    assert sessions_response.status_code == 200

    sessions = sessions_response.json()

    assert len(sessions) == 1
    assert sessions[0]["session_key"] == access_payload["sid"]