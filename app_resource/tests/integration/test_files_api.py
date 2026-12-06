
from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.main import app
from app_resource.models.user import UserModelMB


def test_upload_and_download_file_apiMB(
    client,
    db_session,
    tmp_path,
    monkeypatch,
):

    user = UserModelMB(
        username="fileapiuser",
        email="fileapiuser@example.com",
        hashed_password=None,
        first_name="File",
        last_name="API",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    monkeypatch.setenv(
        "HII_LEARN_STORAGE_PATH",
        str(tmp_path),
    )

    previous_override = app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: user

    try:

        upload_response = client.post(
            "/api/v1/files/upload",
            files={
                "uploaded_file": (
                    "api-test.pdf",
                    b"%PDF-1.4\nAPI integration PDF content",
                    "application/pdf",
                )
            },
        )

        assert upload_response.status_code == 201

        upload_data = upload_response.json()
        file_id = upload_data["file"]["id"]

        assert upload_data["file"]["original_name"] == "api-test.pdf"
        assert upload_data["file_url"] == (
            f"/api/v1/files/{file_id}/download"
        )

        information_response = client.get(
            f"/api/v1/files/{file_id}"
        )

        assert information_response.status_code == 200

        download_response = client.get(
            f"/api/v1/files/{file_id}/download"
        )

        assert download_response.status_code == 200
        assert download_response.content.startswith(b"%PDF-1.4")

    finally:

        if previous_override is None:

            app.dependency_overrides.pop(
                get_current_authenticated_userMB,
                None,
            )

        else:

            app.dependency_overrides[
                get_current_authenticated_userMB
            ] = previous_override
