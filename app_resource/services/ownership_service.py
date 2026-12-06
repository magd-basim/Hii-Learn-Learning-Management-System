
class OwnershipServiceMB:

    def is_resource_ownerMB(
        self,
        current_user_id: int,
        resource_owner_id: int,
    ) -> bool:

        return current_user_id == resource_owner_id

    def ensure_resource_ownerMB(
        self,
        current_user_id: int,
        resource_owner_id: int,
    ) -> bool:

        if not self.is_resource_ownerMB(
            current_user_id=current_user_id,
            resource_owner_id=resource_owner_id,
        ):
            return False

        return True
