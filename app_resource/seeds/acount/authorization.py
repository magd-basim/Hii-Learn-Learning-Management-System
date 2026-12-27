from sqlalchemy import select

from app_resource.models.permission import PermissionModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.role_permission import RolePermissionModelMB
from app_resource.models.user import UserModelMB
from app_resource.models.user_role import UserRoleModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB

from app_resource.utils.authorization_seed import (
    DEFAULT_PERMISSIONS,
    DEFAULT_ROLES,
    ROLE_PERMISSION_CODES,
)


def seed_authorizationMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    roles_by_codeMB = {}

    for role_dataMB in DEFAULT_ROLES:

        roleMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=RoleModelMB,
            lookupMB={
                "code": role_dataMB["code"],
            },
            valuesMB={
                "name": role_dataMB["name"],
                "description": role_dataMB["description"],
                "scope_type": role_dataMB["scope_type"],
                "is_system": True,
                "is_active": True,
            },
        )

        roles_by_codeMB[roleMB.code] = roleMB

        if createdMB:
            contextMB.record_createdMB("roles")
        else:
            contextMB.record_skippedMB("roles")

    permissions_by_codeMB = {}

    for (
        permission_codeMB,
        resourceMB,
        actionMB,
    ) in DEFAULT_PERMISSIONS:

        permissionMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=PermissionModelMB,
            lookupMB={
                "code": permission_codeMB,
            },
            valuesMB={
                "resource": resourceMB,
                "action": actionMB,
                "description": (
                    f"Allows {actionMB} access to "
                    f"{resourceMB} resources"
                ),
                "is_active": True,
            },
        )

        permissions_by_codeMB[
            permission_codeMB
        ] = permissionMB

        if createdMB:
            contextMB.record_createdMB("permissions")
        else:
            contextMB.record_skippedMB("permissions")

    for role_codeMB, permission_codesMB in (
        ROLE_PERMISSION_CODES.items()
    ):

        roleMB = roles_by_codeMB.get(
            role_codeMB
        )

        if roleMB is None:

            raise ValueError(
                f"Missing role definition: {role_codeMB}"
            )

        for permission_codeMB in permission_codesMB:

            permissionMB = permissions_by_codeMB.get(
                permission_codeMB
            )

            if permissionMB is None:

                raise ValueError(
                    "Missing permission definition: "
                    f"{permission_codeMB}"
                )

            assignmentMB, createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=RolePermissionModelMB,
                lookupMB={
                    "role_id": roleMB.id,
                    "permission_id": permissionMB.id,
                },
                valuesMB={},
            )

            if createdMB:
                contextMB.record_createdMB("role_permissions")
            else:
                contextMB.record_skippedMB("role_permissions")

    super_adminMB = dbMB.scalar(
        select(UserModelMB).where(
            UserModelMB.email
            == "superadmin@hii-learn.local"
        )
    )

    adminMB = dbMB.scalar(
        select(UserModelMB).where(
            UserModelMB.email
            == "admin@hii-learn.local"
        )
    )

    if super_adminMB is None or adminMB is None:

        raise RuntimeError(
            "Seed users must be created before authorization "
            "assignments."
        )

    for userMB, role_codeMB in (
        (super_adminMB, "super_admin"),
        (adminMB, "admin"),
    ):

        roleMB = roles_by_codeMB[role_codeMB]

        assignmentMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=UserRoleModelMB,
            lookupMB={
                "user_id": userMB.id,
                "role_id": roleMB.id,
                "scope_key": "system",
            },
            valuesMB={
                "scope_type": "system",
                "scope_id": None,
                "assigned_by_user_id": super_adminMB.id,
                "is_active": True,
            },
        )

        if createdMB:
            contextMB.record_createdMB("user_roles")
        else:
            contextMB.record_skippedMB("user_roles")