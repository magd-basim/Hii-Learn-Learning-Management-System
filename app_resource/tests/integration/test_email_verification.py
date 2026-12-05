from app_resource.core.security import create_access_tokenMB
from app_resource.models.user import UserModelMB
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
    db_session,
):

    register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    user = db_session.query(UserModelMB).filter(
        UserModelMB.email == "emailstudent@example.com"
    ).first()

    access_token = create_access_tokenMB(user.id)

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
    db_session,
):

    register_user_and_capture_verification_token(
        client,
        monkeypatch,
    )

    user = db_session.query(UserModelMB).filter(
        UserModelMB.email == "emailstudent@example.com"
    ).first()

    access_token = create_access_tokenMB(user.id)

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