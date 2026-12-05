from app_resource.services.email_service import EmailServiceMB
from app_resource.models.user import UserModelMB
from app_resource.core.security import verify_passwordMB

def register_password_test_user(
    client,
    mark_user_verifiedMB
):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "passwordstudent",
            "email": "passwordstudent@example.com",
            "password": "OldPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB("passwordstudent@example.com")

    return response

def login_password_test_user(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "passwordstudent@example.com",
            "password": "OldPassword123!",
        },
    )

    return response.json()


def test_request_password_reset_successfully(
    client,
    monkeypatch,
    mark_user_verifiedMB,
):

    register_password_test_user(client, mark_user_verifiedMB)

    sent_tokens = []

    def mock_send_password_reset_email(self, recipient, token):

        sent_tokens.append({
            "recipient": recipient,
            "token": token,
        })

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_password_reset_email,
    )

    response = client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "passwordstudent@example.com",
        },
    )

    assert response.status_code == 200
    assert "If the account exists" in response.json()["message"]

    assert len(sent_tokens) == 1
    assert sent_tokens[0]["recipient"] == "passwordstudent@example.com"


def test_request_password_reset_for_unknown_email(
    client,
    monkeypatch,
):

    sent_tokens = []

    def mock_send_password_reset_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_password_reset_email,
    )

    response = client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "unknown@example.com",
        },
    )

    assert response.status_code == 200
    assert "If the account exists" in response.json()["message"]
    assert sent_tokens == []


def test_request_password_reset_with_invalid_email(client):

    response = client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "invalid-email",
        },
    )

    assert response.status_code == 422


def test_reset_password_successfully(
    client,
    monkeypatch,
    mark_user_verifiedMB,
):

    register_password_test_user(client, mark_user_verifiedMB)

    sent_tokens = []

    def mock_send_password_reset_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_password_reset_email,
    )

    client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "passwordstudent@example.com",
        },
    )

    response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": sent_tokens[0],
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Password reset successfully"

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "passwordstudent@example.com",
            "password": "NewPassword123!",
        },
    )

    assert login_response.status_code == 200


def test_reset_password_with_invalid_token(client):

    response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": "invalid-password-reset-token-" + "x" * 20,
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 401


def test_reset_password_with_short_password(client):

    response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": "valid-looking-token-" + "x" * 30,
            "new_password": "short",
        },
    )

    assert response.status_code == 422


def test_reset_password_token_cannot_be_reused(
    client,
    monkeypatch,
    mark_user_verifiedMB,
):

    register_password_test_user(client, mark_user_verifiedMB)

    sent_tokens = []

    def mock_send_password_reset_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_password_reset_email,
    )

    client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "passwordstudent@example.com",
        },
    )

    token = sent_tokens[0]

    first_response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": token,
            "new_password": "NewPassword123!",
        },
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": token,
            "new_password": "AnotherPassword123!",
        },
    )

    assert second_response.status_code == 401


def test_change_password_requires_authentication(client):

    response = client.post(
        "/api/v1/auth/password/change",
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 401


def test_change_password_successfully(client, mark_user_verifiedMB):

    register_password_test_user(client, mark_user_verifiedMB)

    tokens = login_password_test_user(client)

    response = client.post(
        "/api/v1/auth/password/change",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}",
        },
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Password changed successfully"

    new_login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "passwordstudent@example.com",
            "password": "NewPassword123!",
        },
    )

    assert new_login.status_code == 200


def test_change_password_with_wrong_current_password(client, db_session, mark_user_verifiedMB):

    register_password_test_user(client, mark_user_verifiedMB)

    tokens = login_password_test_user(client)
    assert "access_token" in tokens
    
    response = client.post(
        "/api/v1/auth/password/change",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}",
        },
        json={
            "current_password": "WrongPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 401

    user = db_session.query(UserModelMB).filter(
        UserModelMB.email == "passwordstudent@example.com"
    ).first()

    assert user is not None
    assert user.is_verified is True
    assert user.is_active is True
    assert user.is_locked is False

    assert verify_passwordMB(
        "OldPassword123!",
        user.hashed_password
    )

    assert not verify_passwordMB(
        "NewPassword123!",
        user.hashed_password
    )

    old_password_login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "passwordstudent@example.com",
            "password": "OldPassword123!",
        },
    )

    assert old_password_login.status_code == 200

def test_password_reset_revokes_existing_refresh_token(
    client,
    monkeypatch,
    mark_user_verifiedMB,
):

    register_password_test_user(client, mark_user_verifiedMB)

    old_tokens = login_password_test_user(client)

    sent_tokens = []

    def mock_send_password_reset_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_password_reset_email,
    )

    client.post(
        "/api/v1/auth/password/forgot",
        json={
            "email": "passwordstudent@example.com",
        },
    )

    reset_response = client.post(
        "/api/v1/auth/password/reset",
        json={
            "token": sent_tokens[0],
            "new_password": "NewPassword123!",
        },
    )

    assert reset_response.status_code == 200

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": old_tokens["refresh_token"],
        },
    )

    assert refresh_response.status_code == 401


def test_change_password_revokes_existing_refresh_token(client, mark_user_verifiedMB):

    register_password_test_user(client, mark_user_verifiedMB)

    old_tokens = login_password_test_user(client)

    change_response = client.post(
        "/api/v1/auth/password/change",
        headers={
            "Authorization": f"Bearer {old_tokens['access_token']}",
        },
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert change_response.status_code == 200

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": old_tokens["refresh_token"],
        },
    )

    assert refresh_response.status_code == 401