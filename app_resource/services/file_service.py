
import logging

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.stored_file import StoredFileModelMB
from app_resource.repositories.stored_file_repository import (
    StoredFileRepositoryMB,
)
from app_resource.schemas.stored_file import (
    StoredFileUploadResponseSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.storage_service import StorageServiceMB
from app_resource.services.course_content_service import (
    LessonMaterialServiceMB,
)


logger = logging.getLogger(__name__)


class FileServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.file_repository = StoredFileRepositoryMB(db)
        self.storage_service = StorageServiceMB()
        self.authorization_service = AuthorizationServiceMB(db)
        self.lesson_material_service = LessonMaterialServiceMB(db)

    def get_fileMB(self, file_id: int):

        stored_file = self.file_repository.get_file_by_idMB(
            file_id
        )

        if not stored_file:
            raise UserNotFoundErrorMB("File not found")

        return stored_file

    def user_has_system_file_permissionMB(
        self,
        user_id: int,
        permission_code: str,
    ) -> bool:

        return self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
            scope_id=None,
        )

    async def upload_learning_fileMB(
        self,
        uploaded_file: UploadFile,
        uploaded_by: int,
    ):

        original_name = uploaded_file.filename

        if not original_name:
            raise ValueError("Uploaded file must have a file name")

        mime_type = uploaded_file.content_type or ""

        file_content = await uploaded_file.read(
            self.storage_service.max_file_size + 1
        )

        file_information = (
            self.storage_service.validate_uploaded_fileMB(
                filename=original_name,
                mime_type=mime_type,
                file_content=file_content,
            )
        )

        stored_name = (
            self.storage_service.generate_unique_file_nameMB(
                original_name
            )
        )

        storage_path = self.storage_service.upload_fileMB(
            file_content=file_content,
            stored_name=stored_name,
        )

        try:

            stored_file = self.file_repository.create_file_recordMB({
                "uploaded_by": uploaded_by,
                "original_name": original_name,
                "stored_name": stored_name,
                "storage_path": storage_path,
                "mime_type": file_information["mime_type"],
                "file_extension": file_information["file_extension"],
                "file_size": file_information["file_size"],
                "storage_provider": "local",
            })

            self.db.commit()
            self.db.refresh(stored_file)

            return StoredFileUploadResponseSchemaMB(
                file=stored_file,
                file_url=self.storage_service.get_file_urlMB(
                    stored_file.id
                ),
            )

        except Exception:

            self.db.rollback()

            try:
                self.storage_service.delete_fileMB(storage_path)

            except Exception:
                logger.exception(
                    "Failed to remove uploaded file after database failure"
                )

            raise

        finally:
            await uploaded_file.close()

    def validate_file_ownershipMB(
        self,
        stored_file: StoredFileModelMB,
        user_id: int,
    ) -> bool:

        return stored_file.uploaded_by == user_id

    def validate_file_accessMB(
        self,
        stored_file: StoredFileModelMB,
        user_id: int,
    ) -> bool:

        if self.validate_file_ownershipMB(
            stored_file,
            user_id,
        ):
            return True

        if self.user_has_system_file_permissionMB(
            user_id,
            "file.read",
        ):
            return True

        material_references = (
            self.file_repository.get_lesson_material_referencesMB(
                stored_file.id
            )
        )

        for material in material_references:

            try:

                self.lesson_material_service.validate_material_accessMB(
                    material_id=material.id,
                    user_id=user_id,
                )

                return True

            except PermissionDeniedErrorMB:
                continue

            except ResourceAccessDeniedErrorMB:
                continue

        raise PermissionDeniedErrorMB(
            "You do not have permission to access this file"
        )

    def get_file_informationMB(
        self,
        file_id: int,
        user_id: int,
    ):

        stored_file = self.get_fileMB(file_id)

        self.validate_file_accessMB(
            stored_file,
            user_id,
        )

        return {
            "file": stored_file,
            "file_url": self.storage_service.get_file_urlMB(
                stored_file.id
            ),
        }

    def get_file_for_downloadMB(
        self,
        file_id: int,
        user_id: int,
    ):

        stored_file = self.get_fileMB(file_id)

        self.validate_file_accessMB(
            stored_file,
            user_id,
        )

        try:

            file_path = self.storage_service.get_file_pathMB(
                stored_file.storage_path
            )

        except FileNotFoundError:
            raise UserNotFoundErrorMB(
                "Stored file was not found"
            )

        return stored_file, file_path

    def delete_learning_fileMB(
        self,
        file_id: int,
        user_id: int,
    ):

        stored_file = self.get_fileMB(file_id)

        is_owner = self.validate_file_ownershipMB(
            stored_file,
            user_id,
        )

        has_delete_permission = (
            self.user_has_system_file_permissionMB(
                user_id,
                "file.delete",
            )
        )

        if not is_owner and not has_delete_permission:
            raise PermissionDeniedErrorMB(
                "You cannot delete a file uploaded by another user"
            )

        material_references = (
            self.file_repository.get_lesson_material_referencesMB(
                file_id
            )
        )

        if material_references:
            raise ResourceAccessDeniedErrorMB(
                "This file is used by learning content and cannot be deleted"
            )

        storage_path = stored_file.storage_path

        try:

            self.file_repository.delete_file_recordMB(
                stored_file
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        try:

            self.storage_service.delete_fileMB(
                storage_path
            )

        except Exception:

            logger.exception(
                "File metadata was deleted but physical file cleanup failed"
            )

        return True
