
from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.notification import (
    NotificationListResponseSchemaMB,
    NotificationResponseSchemaMB,
)
from app_resource.services.notification_service import (
    NotificationServiceMB,
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@router.get(
    "",
    response_model=NotificationListResponseSchemaMB,
)
def get_user_notifications_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    unread_only: bool = Query(default=False),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = NotificationServiceMB(db)

    return service.get_user_notificationsMB(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        unread_only=unread_only,
    )


@router.get(
    "/unread-count",
)
def get_unread_notification_count_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = NotificationServiceMB(db)

    return service.get_unread_notification_countMB(
        user_id=current_user.id
    )


@router.post(
    "/{notification_id}/read",
    response_model=NotificationResponseSchemaMB,
)
def mark_notification_as_read_endpointMB(
    notification_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = NotificationServiceMB(db)

    return service.mark_notification_as_readMB(
        notification_id=notification_id,
        requesting_user_id=current_user.id,
    )


@router.post(
    "/read-all",
)
def mark_all_notifications_as_read_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = NotificationServiceMB(db)

    return service.mark_all_notifications_as_readMB(
        user_id=current_user.id
    )


@router.delete(
    "/{notification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_notification_endpointMB(
    notification_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = NotificationServiceMB(db)

    service.delete_notificationMB(
        notification_id=notification_id,
        requesting_user_id=current_user.id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
