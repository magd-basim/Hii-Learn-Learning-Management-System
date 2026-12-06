
import asyncio
from io import BytesIO

import pytest

from fastapi import UploadFile
from starlette.datastructures import Headers

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.repositories.stored_file_repository import (
    StoredFileRepositoryMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.file_service import FileServiceMB


@pytest.fixture
def file_ownerMB(db_session):

    user = UserModelMB(
        username="fileowner",
        email="fileowner@example.com",
        hashed_password=None,
        first_name="File",
        last_name="Owner",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def another_file_userMB(db_session):

    user = UserModelMB(
        username="anotherfileuser",
        email="anotherfileuser@example.com",
        hashed_password=None,
        first_name="Another",
        last_name="User",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture
def pdf_uploadMB():

    return UploadFile(
        file=BytesIO(
            b"%PDF-1.4\nTest PDF document content"
        ),
        filename="lesson.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )


@pytest.fixture
def file_storage_environmentMB(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "HII_LEARN_STORAGE_PATH",
        str(tmp_path),
    )

    monkeypatch.setenv(
        "HII_LEARN_MAX_FILE_SIZE",
        str(20 * 1024 * 1024),
    )

    return tmp_path


def test_upload_valid_pdfMB(
    db_session,
    file_ownerMB,
    pdf_uploadMB,
    file_storage_environmentMB,
):

    service = FileServiceMB(db_session)

    result = asyncio.run(
        service.upload_learning_fileMB(
            uploaded_file=pdf_uploadMB,
            uploaded_by=file_ownerMB.id,
        )
    )

    assert result.file.id is not None
    assert result.file.original_name == "lesson.pdf"
    assert result.file.file_extension == ".pdf"
    assert result.file.mime_type == "application/pdf"
    assert result.file.file_size > 0
    assert result.file.storage_provider == "local"

    stored_path = (
        file_storage_environmentMB
        / result.file.storage_path
    )

    assert stored_path.exists()


def test_reject_unsupported_file_extensionMB(
    db_session,
    file_ownerMB,
    file_storage_environmentMB,
):

    uploaded_file = UploadFile(
        file=BytesIO(b"malicious executable content"),
        filename="malware.exe",
        headers=Headers({
            "content-type": "application/octet-stream",
        }),
    )

    service = FileServiceMB(db_session)

    with pytest.raises(ValueError):

        asyncio.run(
            service.upload_learning_fileMB(
                uploaded_file,
                file_ownerMB.id,
            )
        )


def test_reject_invalid_pdf_signatureMB(
    db_session,
    file_ownerMB,
    file_storage_environmentMB,
):

    uploaded_file = UploadFile(
        file=BytesIO(b"This is not a PDF file"),
        filename="invalid.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    service = FileServiceMB(db_session)

    with pytest.raises(ValueError):

        asyncio.run(
            service.upload_learning_fileMB(
                uploaded_file,
                file_ownerMB.id,
            )
        )


def test_reject_oversized_fileMB(
    db_session,
    file_ownerMB,
    file_storage_environmentMB,
    monkeypatch,
):

    monkeypatch.setenv(
        "HII_LEARN_MAX_FILE_SIZE",
        "10",
    )

    uploaded_file = UploadFile(
        file=BytesIO(b"%PDF-1.4-TOO-LARGE"),
        filename="large.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    service = FileServiceMB(db_session)

    with pytest.raises(ValueError):

        asyncio.run(
            service.upload_learning_fileMB(
                uploaded_file,
                file_ownerMB.id,
            )
        )


def test_duplicate_original_names_use_unique_storage_namesMB(
    db_session,
    file_ownerMB,
    file_storage_environmentMB,
):

    service = FileServiceMB(db_session)

    first_upload = UploadFile(
        file=BytesIO(b"%PDF-1.4\nFirst document"),
        filename="same-name.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    second_upload = UploadFile(
        file=BytesIO(b"%PDF-1.4\nSecond document"),
        filename="same-name.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    first_result = asyncio.run(
        service.upload_learning_fileMB(
            first_upload,
            file_ownerMB.id,
        )
    )

    second_result = asyncio.run(
        service.upload_learning_fileMB(
            second_upload,
            file_ownerMB.id,
        )
    )

    assert first_result.file.original_name == "same-name.pdf"
    assert second_result.file.original_name == "same-name.pdf"

    assert (
        first_result.file.stored_name
        != second_result.file.stored_name
    )


def test_database_failure_removes_uploaded_fileMB(
    db_session,
    file_ownerMB,
    file_storage_environmentMB,
    monkeypatch,
):

    def fail_create_file_recordMB(
        self,
        file_data,
    ):

        raise RuntimeError(
            "Simulated database operation failure"
        )

    monkeypatch.setattr(
        StoredFileRepositoryMB,
        "create_file_recordMB",
        fail_create_file_recordMB,
    )

    uploaded_file = UploadFile(
        file=BytesIO(b"%PDF-1.4\nTemporary PDF"),
        filename="temporary.pdf",
        headers=Headers({
            "content-type": "application/pdf",
        }),
    )

    service = FileServiceMB(db_session)

    with pytest.raises(RuntimeError):

        asyncio.run(
            service.upload_learning_fileMB(
                uploaded_file,
                file_ownerMB.id,
            )
        )

    learning_directory = (
        file_storage_environmentMB
        / "learning"
    )

    if learning_directory.exists():

        assert list(learning_directory.iterdir()) == []


def test_file_owner_can_get_file_informationMB(
    db_session,
    file_ownerMB,
    pdf_uploadMB,
    file_storage_environmentMB,
):

    service = FileServiceMB(db_session)

    upload_result = asyncio.run(
        service.upload_learning_fileMB(
            pdf_uploadMB,
            file_ownerMB.id,
        )
    )

    file_information = service.get_file_informationMB(
        upload_result.file.id,
        file_ownerMB.id,
    )

    assert file_information["file"].id == upload_result.file.id


def test_other_user_cannot_access_private_fileMB(
    db_session,
    file_ownerMB,
    another_file_userMB,
    pdf_uploadMB,
    file_storage_environmentMB,
    monkeypatch,
):

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        lambda self, user_id, permission_code, scope_type="system", scope_id=None: False,
    )

    service = FileServiceMB(db_session)

    upload_result = asyncio.run(
        service.upload_learning_fileMB(
            pdf_uploadMB,
            file_ownerMB.id,
        )
    )

    with pytest.raises(PermissionDeniedErrorMB):

        service.get_file_informationMB(
            upload_result.file.id,
            another_file_userMB.id,
        )


def test_other_user_cannot_delete_private_fileMB(
    db_session,
    file_ownerMB,
    another_file_userMB,
    pdf_uploadMB,
    file_storage_environmentMB,
    monkeypatch,
):

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        lambda self, user_id, permission_code, scope_type="system", scope_id=None: False,
    )

    service = FileServiceMB(db_session)

    upload_result = asyncio.run(
        service.upload_learning_fileMB(
            pdf_uploadMB,
            file_ownerMB.id,
        )
    )

    with pytest.raises(PermissionDeniedErrorMB):

        service.delete_learning_fileMB(
            upload_result.file.id,
            another_file_userMB.id,
        )
