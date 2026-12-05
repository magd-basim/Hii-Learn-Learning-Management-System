
from app_resource.services.email_service import EmailServiceMB


def register_user_and_capture_verification_token(
    client,
    monkeypatch,
):

    captured_tokens = []

    def mock_send_verification_email(self, recipient, token):

        captured_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "emailstudent",
            "email": "emailstudent@example.com",
            "password": "StrongPassword123!",
            "first_name": "Ahmed",
            "last_name": "Ali",
        },
    )

    assert response.status_code == 201

    return captured_tokens[0]


def login_user(client):

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "emailstudent@example.com",
            "password": "StrongPassword123!",
        },
    )

    return response.json()["access_token"]


def test_confirm_email_verification_successfully(
    client,
    monkeypatch,
):

    token = register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": token},
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is True


def test_confirm_email_verification_with_invalid_token(client):

    response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": "invalid-verification-token-" + "x" * 20},
    )

    assert response.status_code == 401


def test_confirm_email_verification_with_used_token(
    client,
    monkeypatch,
):

    token = register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    first_response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": token},
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": token},
    )

    assert second_response.status_code == 401


def test_send_email_verification_requires_authentication(client):

    response = client.post(
        "/api/v1/auth/email-verification/send",
    )

    assert response.status_code == 401


def test_send_email_verification_successfully(
    client,
    monkeypatch,
):

    register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    access_token = login_user(client)

    sent_tokens = []

    def mock_send_verification_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/email-verification/send",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is False
    assert len(sent_tokens) == 1


def test_resend_email_verification_successfully(
    client,
    monkeypatch,
):

    register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    access_token = login_user(client)

    sent_tokens = []

    def mock_send_verification_email(self, recipient, token):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/email-verification/resend",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is False
    assert len(sent_tokens) == 1


def test_resend_email_verification_requires_authentication(client):

    response = client.post(
        "/api/v1/auth/email-verification/resend",
    )

    assert response.status_code == 401
