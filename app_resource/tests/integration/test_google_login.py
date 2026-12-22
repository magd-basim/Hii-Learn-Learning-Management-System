from app_resource.core.config import settings

from app_resource.services.external_auth_service import (
    ExternalAuthServiceMB,
)


def test_google_login_redirects_to_provider(
    client,
    monkeypatch,
):

    def mock_authorization_url(self):
        return "https://accounts.google.com/test-login"

    monkeypatch.setattr(
        ExternalAuthServiceMB,
        "create_google_authorization_urlMB",
        mock_authorization_url,
    )

    response = client.get(
        "/api/v1/auth/google/login",
        follow_redirects=False,
    )

    assert response.status_code == 307

    assert (
        response.headers["location"]
        == "https://accounts.google.com/test-login"
    )


def test_external_accounts_requires_authentication(
    client,
):

    response = client.get(
        "/api/v1/auth/external-accounts"
    )

    assert response.status_code in (401, 403)


def test_google_callback_returns_popup_message(
    client,
    monkeypatch,
):

    monkeypatch.setattr(
        settings,
        "FRONTEND_URL",
        "https://hii-learn.example",
    )

    def mock_login(
        self,
        authorization_code,
        state,
        device_name=None,
        ip_address=None,
    ):
        return {
            "message": "Google login successful",
            "linked": False,
            "requires_two_factor": False,
            "access_token": "test-access-token",
            "refresh_token": "test-refresh-token",
            "token_type": "bearer",
            "expires_in": 1800,
        }

    monkeypatch.setattr(
        ExternalAuthServiceMB,
        "login_with_googleMB",
        mock_login,
    )

    response = client.get(
        "/api/v1/auth/google/callback",
        params={
            "code": "test-code",
            "state": "valid-state",
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "content-type"
    ].startswith("text/html")

    assert "HII_LEARN_GOOGLE_AUTH" in response.text

    assert "postMessage" in response.text

    assert "https://hii-learn.example" in response.text

    assert "test-access-token" in response.text

    assert "Cache-Control" in response.headers

    assert "no-store" in response.headers[
        "Cache-Control"
    ]


def test_google_callback_reports_invalid_state_to_popup(
    client,
    monkeypatch,
):

    def mock_login(
        self,
        authorization_code,
        state,
        device_name=None,
        ip_address=None,
    ):
        from app_resource.core.exceptions import (
            ExternalAuthStateErrorMB,
        )

        raise ExternalAuthStateErrorMB(
            "Invalid OAuth state"
        )

    monkeypatch.setattr(
        ExternalAuthServiceMB,
        "login_with_googleMB",
        mock_login,
    )

    response = client.get(
        "/api/v1/auth/google/callback",
        params={
            "code": "test-code",
            "state": "invalid-state",
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "content-type"
    ].startswith("text/html")

    assert "HII_LEARN_GOOGLE_AUTH" in response.text

    assert "Google sign-in could not be completed" in response.text