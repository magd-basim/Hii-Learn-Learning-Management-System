from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    RoleUpdateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)


class RoleServiceMB:

    VALID_SCOPE_TYPES = ("system", "course")

    def __init__(self, db: Session):
        self.db = db
        self.role_repository = RoleRepositoryMB(db)
        self.user_repository = UserRepositoryMB(db)

    def create_roleMB(
        self,
        role_data: RoleCreateSchemaMB,
    ):

        if role_data.scope_type not in self.VALID_SCOPE_TYPES:
            raise ValueError("Invalid role scope type")

        if self.role_repository.get_role_by_codeMB(role_data.code):
            raise UserAlreadyExistsErrorMB("Role code already exists")

        if self.role_repository.get_role_by_nameMB(role_data.name):
            raise UserAlreadyExistsErrorMB("Role name already exists")

        try:
            role = self.role_repository.create_roleMB({
                **role_data.model_dump(),
                "is_system": False,
                "is_active": True,
            })

            self.db.commit()
            self.db.refresh(role)

            return role

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB("Role already exists")

        except Exception:
            self.db.rollback()
            raise

    def get_roleMB(self, role_id: int):

        role = self.role_repository.get_role_by_idMB(role_id)

        if not role:
            raise UserNotFoundErrorMB("Role not found")

        return role

    def get_rolesMB(
        self,
        scope_type: str | None = None,
        active_only: bool = False,
    ):

        if (
            scope_type is not None
            and scope_type not in self.VALID_SCOPE_TYPES
        ):
            raise ValueError("Invalid role scope type")

        return self.role_repository.get_rolesMB(
            scope_type=scope_type,
            active_only=active_only,
        )

    def update_roleMB(
        self,
        role_id: int,
        update_data: RoleUpdateSchemaMB,
    ):

        role = self.get_roleMB(role_id)

        if role.is_system and update_data.name is not None:
            raise ValueError("System role names cannot be changed")

        data = update_data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        if not data:
            return role

        if "name" in data:
            existing_role = self.role_repository.get_role_by_nameMB(
                data["name"]
            )

            if existing_role and existing_role.id != role_id:
                raise UserAlreadyExistsErrorMB("Role name already exists")

        try:
            role = self.role_repository.update_roleMB(role, data)

            self.db.commit()
            self.db.refresh(role)

            return role

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB("Role already exists")

        except Exception:
            self.db.rollback()
            raise

    def delete_roleMB(self, role_id: int):

        role = self.get_roleMB(role_id)

        if role.is_system:
            raise ValueError("System roles cannot be deleted")

        try:
            self.role_repository.delete_roleMB(role)
            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def assign_role_to_userMB(
        self,
        assignment_data: UserRoleAssignmentCreateSchemaMB,
        assigned_by_user_id: int | None = None,
    ):

        user = self.user_repository.get_user_by_idMB(
            assignment_data.user_id
        )

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if not user.is_active:
            raise ValueError("Cannot assign a role to an inactive user")

        if assigned_by_user_id is not None:
            assigning_user = self.user_repository.get_user_by_idMB(
                assigned_by_user_id
            )

            if not assigning_user:
                raise UserNotFoundErrorMB("Assigning user not found")

        role = self.get_roleMB(assignment_data.role_id)

        if not role.is_active:
            raise ValueError("Cannot assign an inactive role")

        if role.scope_type != assignment_data.scope_type:
            raise ValueError("Role scope does not match assignment scope")

        if assignment_data.scope_type == "system":

            if assignment_data.scope_id is not None:
                raise ValueError(
                    "System role assignment cannot have a scope ID"
                )

            scope_key = "system"

        else:

            if assignment_data.scope_id is None:
                raise ValueError(
                    "Course role assignment requires a course ID"
                )

            scope_key = f"course:{assignment_data.scope_id}"

        if (
            assignment_data.starts_at
            and assignment_data.expires_at
            and assignment_data.expires_at <= assignment_data.starts_at
        ):
            raise ValueError(
                "Role assignment expiry must be after its start time"
            )

        existing_assignment = (
            self.role_repository.get_user_role_assignmentMB(
                user_id=assignment_data.user_id,
                role_id=assignment_data.role_id,
                scope_key=scope_key,
            )
        )

        if existing_assignment:
            raise UserAlreadyExistsErrorMB(
                "User already has this role in the requested scope"
            )

        try:
            assignment = self.role_repository.create_user_role_assignmentMB({
                "user_id": assignment_data.user_id,
                "role_id": assignment_data.role_id,
                "scope_type": assignment_data.scope_type,
                "scope_id": assignment_data.scope_id,
                "scope_key": scope_key,
                "assigned_by_user_id": assigned_by_user_id,
                "starts_at": assignment_data.starts_at,
                "expires_at": assignment_data.expires_at,
                "is_active": True,
            })

            self.db.commit()
            self.db.refresh(assignment)

            return assignment

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "User already has this role in the requested scope"
            )

        except Exception:
            self.db.rollback()
            raise

    def assign_temporary_roleMB(
        self,
        user_id: int,
        role_id: int,
        scope_type: str,
        expires_at: datetime,
        scope_id: int | None = None,
        assigned_by_user_id: int | None = None,
        starts_at: datetime | None = None,
    ):

        if expires_at is None:
            raise ValueError("Temporary role requires an expiry date")

        current_time = datetime.now(timezone.utc)

        if expires_at <= current_time:
            raise ValueError("Temporary role expiry must be in the future")

        if starts_at is None:
            starts_at = current_time

        if expires_at <= starts_at:
            raise ValueError(
                "Role expiry must be later than its start time"
            )

        assignment_data = UserRoleAssignmentCreateSchemaMB(
            user_id=user_id,
            role_id=role_id,
            scope_type=scope_type,
            scope_id=scope_id,
            starts_at=starts_at,
            expires_at=expires_at,
        )

        return self.assign_role_to_userMB(
            assignment_data=assignment_data,
            assigned_by_user_id=assigned_by_user_id,
        )

    def get_user_rolesMB(
        self,
        user_id: int,
        scope_type: str | None = None,
        scope_id: int | None = None,
        active_only: bool = True,
    ):

        user = self.user_repository.get_user_by_idMB(user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if (
            scope_type is not None
            and scope_type not in self.VALID_SCOPE_TYPES
        ):
            raise ValueError("Invalid role scope type")

        if scope_type == "course" and scope_id is None:
            raise ValueError("Course scope requires a course ID")

        return self.role_repository.get_user_role_assignmentsMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=active_only,
        )

    def revoke_user_roleMB(
        self,
        assignment_id: int,
        user_id: int,
    ):

        assignments = self.role_repository.get_user_role_assignmentsMB(
            user_id=user_id,
            active_only=False,
        )

        assignment = next(
            (
                item for item in assignments
                if item.id == assignment_id
            ),
            None,
        )

        if not assignment:
            raise UserNotFoundErrorMB(
                "User role assignment not found"
            )

        try:
            self.role_repository.update_user_role_assignmentMB(
                assignment,
                {"is_active": False},
            )

            self.db.commit()

            return assignment

        except Exception:
            self.db.rollback()
            raise