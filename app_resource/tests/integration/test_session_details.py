
from app_resource.core.security import decode_access_tokenMB


def register_session_test_userMB(
    client,
    mark_user_verifiedMB,
    username,
    email,
):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "StrongPassword123!",
            "first_name": "Session",
            "last_name": "Tester",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB(email)


def login_session_test_userMB(
    client,
    email,
):

    return client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "StrongPassword123!",
        },
    )


def get_auth_headersMB(access_token):

    return {
        "Authorization": f"Bearer {access_token}"
    }


def test_user_can_get_own_session_detailsMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
        "session_details_user",
        "session_details@example.com",
    )

    login_response = login_session_test_userMB(
        client,
        "session_details@example.com",
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]

    session_key = decode_access_tokenMB(
        access_token
    )["sid"]

    response = client.get(
        f"/api/v1/auth/sessions/{session_key}",
        headers=get_auth_headersMB(access_token),
    )

    assert response.status_code == 200

    assert response.json()["session_key"] == session_key


def test_user_cannot_get_another_user_session_detailsMB(
    client,
    mark_user_verifiedMB,
):

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
        "session_owner_user",
        "session_owner@example.com",
    )

    owner_login = login_session_test_userMB(
        client,
        "session_owner@example.com",
    )

    assert owner_login.status_code == 200

    owner_token = owner_login.json()["access_token"]

    owner_session_key = decode_access_tokenMB(
        owner_token
    )["sid"]

    register_session_test_userMB(
        client,
        mark_user_verifiedMB,
        "session_other_user",
        "session_other@example.com",
    )

    other_login = login_session_test_userMB(
        client,
        "session_other@example.com",
    )

    assert other_login.status_code == 200

    other_token = other_login.json()["access_token"]

    response = client.get(
        f"/api/v1/auth/sessions/{owner_session_key}",
        headers=get_auth_headersMB(other_token),
    )

    assert response.status_code == 404
