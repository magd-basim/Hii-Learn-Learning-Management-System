
from fastapi import Depends, HTTPException, Request, status

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB
from app_resource.services.ownership_service import (
    OwnershipServiceMB,
)


def require_resource_ownerMB(owner_id_param: str):

    if not owner_id_param:
        raise ValueError("Owner ID parameter is required")

    def resource_owner_dependencyMB(
        request: Request,
        current_user: UserModelMB = Depends(
            get_current_authenticated_userMB
        ),
    ):

        raw_owner_id = request.path_params.get(owner_id_param)

        if raw_owner_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Resource owner ID is missing",
            )

        try:
            resource_owner_id = int(raw_owner_id)

        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid resource owner ID",
            )

        ownership_service = OwnershipServiceMB()

        is_owner = ownership_service.ensure_resource_ownerMB(
            current_user_id=current_user.id,
            resource_owner_id=resource_owner_id,
        )

        if not is_owner:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not own this resource",
            )

        return current_user

    return resource_owner_dependencyMB
