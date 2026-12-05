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


def test_google_callback_rejects_invalid_state(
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

    assert response.status_code == 401