from urllib.parse import urlparse, parse_qs

import pytest
from cryptography.fernet import Fernet
from pydantic import SecretStr

from app_resource.core.config import settings
from app_resource.core.exceptions import ExternalAuthStateErrorMB
from app_resource.models.oauth_login_attempt import (
    OAuthLoginAttemptModelMB,
)
from app_resource.services.external_auth_service import (
    ExternalAuthServiceMB,
)


@pytest.fixture
def external_auth_service(db_session, monkeypatch):

    monkeypatch.setattr(
        settings,
        "GOOGLE_CLIENT_ID",
        "test-google-client-id",
    )

    monkeypatch.setattr(
        settings,
        "GOOGLE_CLIENT_SECRET",
        "test-google-client-secret",
    )

    monkeypatch.setattr(
        settings,
        "GOOGLE_REDIRECT_URI",
        "http://localhost:8000/api/v1/auth/google/callback",
    )

    monkeypatch.setattr(
        settings,
        "GOOGLE_OAUTH_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    return ExternalAuthServiceMB(db_session)


def test_generate_google_authorization_url(
    external_auth_service,
    db_session,
):

    url = (
        external_auth_service.create_google_authorization_urlMB()
    )

    parsed_url = urlparse(url)

    params = parse_qs(parsed_url.query)

    assert params["client_id"][0] == "test-google-client-id"

    assert params["response_type"][0] == "code"

    assert params["scope"][0] == "openid email profile"

    assert params["code_challenge_method"][0] == "S256"

    assert params["state"][0]

    assert params["nonce"][0]

    attempt = db_session.query(
        OAuthLoginAttemptModelMB
    ).first()

    assert attempt is not None

    assert attempt.used_at is None


def test_pkce_challenge_generation(
    external_auth_service,
):

    verifier = "test-verifier-value"

    challenge = (
        external_auth_service.generate_pkce_challengeMB(
            verifier
        )
    )

    assert challenge

    assert challenge != verifier


def test_oauth_state_cannot_be_reused(
    external_auth_service,
):

    url = (
        external_auth_service.create_google_authorization_urlMB()
    )

    state = parse_qs(
        urlparse(url).query
    )["state"][0]

    external_auth_service.consume_google_login_attemptMB(
        state
    )

    with pytest.raises(ExternalAuthStateErrorMB):

        external_auth_service.consume_google_login_attemptMB(
            state
        )


def test_invalid_oauth_state_is_rejected(
    external_auth_service,
):

    with pytest.raises(ExternalAuthStateErrorMB):

        external_auth_service.consume_google_login_attemptMB(
            "invalid-state-value"
        )