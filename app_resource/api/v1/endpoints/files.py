
from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.stored_file import (
    StoredFileResponseSchemaMB,
    StoredFileUploadResponseSchemaMB,
)
from app_resource.services.file_service import FileServiceMB


router = APIRouter(
    prefix="/files",
    tags=["File Management"],
)


@router.post(
    "/upload",
    response_model=StoredFileUploadResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
async def upload_file_endpointMB(
    uploaded_file: UploadFile = File(...),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    file_service = FileServiceMB(db)

    return await file_service.upload_learning_fileMB(
        uploaded_file=uploaded_file,
        uploaded_by=current_user.id,
    )


@router.get(
    "/{file_id}",
    response_model=StoredFileUploadResponseSchemaMB,
)
def get_file_information_endpointMB(
    file_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    file_service = FileServiceMB(db)

    return file_service.get_file_informationMB(
        file_id=file_id,
        user_id=current_user.id,
    )


@router.get(
    "/{file_id}/download",
)
def download_file_endpointMB(
    file_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    file_service = FileServiceMB(db)

    stored_file, file_path = (
        file_service.get_file_for_downloadMB(
            file_id=file_id,
            user_id=current_user.id,
        )
    )

    return FileResponse(
        path=file_path,
        filename=stored_file.original_name,
        media_type=stored_file.mime_type,
        content_disposition_type="attachment",
    )


@router.delete(
    "/{file_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_file_endpointMB(
    file_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    file_service = FileServiceMB(db)

    file_service.delete_learning_fileMB(
        file_id=file_id,
        user_id=current_user.id,
    )

    return None
