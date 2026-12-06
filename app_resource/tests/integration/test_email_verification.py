
from app_resource.core.config import settings

from app_resource.models.user import UserModelMB

from app_resource.services.email_service import EmailServiceMB


def register_user_and_capture_verification_tokenMB(
    client,
    monkeypatch,
):

    captured_tokens = []

    def mock_send_verification_emailMB(
        self,
        recipient,
        token,
    ):

        captured_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_emailMB,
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

    assert len(captured_tokens) == 1

    return captured_tokens[0]


def test_confirm_email_verification_successfullyMB(
    client,
    monkeypatch,
):

    token = register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={
            "token": token,
        },
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is True


def test_confirm_email_verification_with_invalid_tokenMB(
    client,
):

    response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={
            "token": "invalid-verification-token-" + "x" * 20,
        },
    )

    assert response.status_code == 401


def test_confirm_email_verification_with_used_tokenMB(
    client,
    monkeypatch,
):

    token = register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    first_response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={
            "token": token,
        },
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={
            "token": token,
        },
    )

    assert second_response.status_code == 401


def test_send_email_verification_without_authenticationMB(
    client,
):

    response = client.post(
        "/api/v1/auth/email-verification/send",
        json={
            "email": "unknown@example.com",
        },
    )

    assert response.status_code == 200

    assert "If the account exists" in response.json()["message"]


def test_send_email_verification_successfullyMB(
    client,
    monkeypatch,
):

    register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    monkeypatch.setattr(
        settings,
        "EMAIL_VERIFICATION_RESEND_WAIT_SECONDS",
        0,
    )

    sent_tokens = []

    def mock_send_verification_emailMB(
        self,
        recipient,
        token,
    ):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_emailMB,
    )

    response = client.post(
        "/api/v1/auth/email-verification/send",
        json={
            "email": "emailstudent@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is False
    assert len(sent_tokens) == 1


def test_resend_email_verification_without_authenticationMB(
    client,
):

    response = client.post(
        "/api/v1/auth/email-verification/resend",
        json={
            "email": "unknown@example.com",
        },
    )

    assert response.status_code == 200

    assert "If the account exists" in response.json()["message"]


def test_resend_email_verification_successfullyMB(
    client,
    monkeypatch,
):

    register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    monkeypatch.setattr(
        settings,
        "EMAIL_VERIFICATION_RESEND_WAIT_SECONDS",
        0,
    )

    sent_tokens = []

    def mock_send_verification_emailMB(
        self,
        recipient,
        token,
    ):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_emailMB,
    )

    response = client.post(
        "/api/v1/auth/email-verification/resend",
        json={
            "email": "emailstudent@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json()["is_verified"] is False
    assert len(sent_tokens) == 1


def test_resend_rate_limit_does_not_send_another_emailMB(
    client,
    monkeypatch,
):

    initial_token = register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    sent_tokens = []

    def mock_send_verification_emailMB(
        self,
        recipient,
        token,
    ):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_emailMB,
    )

    response = client.post(
        "/api/v1/auth/email-verification/resend",
        json={
            "email": "emailstudent@example.com",
        },
    )

    assert response.status_code == 200

    assert "If the account exists" in response.json()["message"]

    assert len(sent_tokens) == 0

    assert initial_token is not None


def test_verified_email_does_not_receive_another_tokenMB(
    client,
    monkeypatch,
    db_session,
):

    token = register_user_and_capture_verification_tokenMB(
        client,
        monkeypatch,
    )

    verification_response = client.post(
        "/api/v1/auth/email-verification/confirm",
        json={
            "token": token,
        },
    )

    assert verification_response.status_code == 200

    user = db_session.query(UserModelMB).filter(
        UserModelMB.email == "emailstudent@example.com"
    ).first()

    assert user.is_verified is True

    sent_tokens = []

    def mock_send_verification_emailMB(
        self,
        recipient,
        token,
    ):

        sent_tokens.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_verification_emailMB,
    )

    response = client.post(
        "/api/v1/auth/email-verification/resend",
        json={
            "email": "emailstudent@example.com",
        },
    )

    assert response.status_code == 200
    assert len(sent_tokens) == 0
