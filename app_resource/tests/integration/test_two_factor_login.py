
from datetime import datetime, timezone

import pyotp

from cryptography.fernet import Fernet
from pydantic import SecretStr

from app_resource.core.config import settings


def register_two_factor_test_userMB(
    client,
    mark_user_verifiedMB,
):

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "twofactorstudent",
            "email": "twofactorstudent@example.com",
            "password": "StrongPassword123!",
            "first_name": "Test",
            "last_name": "Student",
        },
    )

    assert response.status_code == 201

    mark_user_verifiedMB(
        "twofactorstudent@example.com"
    )


def test_totp_login_requires_verification_and_creates_sessionMB(
    client,
    mark_user_verifiedMB,
    monkeypatch,
):

    monkeypatch.setattr(
        settings,
        "TWO_FACTOR_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    register_two_factor_test_userMB(
        client,
        mark_user_verifiedMB,
    )

    initial_login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "twofactorstudent@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert initial_login_response.status_code == 200

    initial_tokens = initial_login_response.json()

    assert "access_token" in initial_tokens
    assert "refresh_token" in initial_tokens

    authorization_headers = {
        "Authorization": (
            f"Bearer {initial_tokens['access_token']}"
        )
    }

    setup_response = client.post(
        "/api/v1/two-factor/setup/totp",
        headers=authorization_headers,
    )

    assert setup_response.status_code == 200

    secret = setup_response.json()["secret"]

    totp = pyotp.TOTP(secret)

    setup_code = totp.now()

    enable_response = client.post(
        "/api/v1/two-factor/enable",
        headers=authorization_headers,
        json={
            "code": setup_code,
        },
    )

    assert enable_response.status_code == 200
    assert "recovery_codes" in enable_response.json()

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "twofactorstudent@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert login_response.status_code == 200

    challenge_data = login_response.json()

    assert challenge_data["requires_two_factor"] is True
    assert challenge_data["method"] == "totp"
    assert "challenge_token" in challenge_data

    assert "access_token" not in challenge_data
    assert "refresh_token" not in challenge_data

    next_counter = (
        totp.timecode(datetime.now(timezone.utc)) + 1
    )

    verification_code = totp.generate_otp(
        next_counter
    )

    verification_response = client.post(
        "/api/v1/auth/login/verify-two-factor",
        json={
            "challenge_token": challenge_data["challenge_token"],
            "code": verification_code,
        },
    )

    assert verification_response.status_code == 200

    verified_tokens = verification_response.json()

    assert "access_token" in verified_tokens
    assert "refresh_token" in verified_tokens

    reused_challenge_response = client.post(
        "/api/v1/auth/login/verify-two-factor",
        json={
            "challenge_token": challenge_data["challenge_token"],
            "code": verification_code,
        },
    )

    assert reused_challenge_response.status_code == 401
