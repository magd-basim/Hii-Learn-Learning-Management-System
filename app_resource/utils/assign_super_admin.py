
from app_resource.database.database import SessionLocal
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.schemas.role import UserRoleAssignmentCreateSchemaMB
from app_resource.services.role_service import RoleServiceMB


def assign_super_adminMB():

    email = input("Enter the user's email: ").strip().lower()

    if not email:
        print("Email is required")
        return

    db = SessionLocal()

    try:
        user_repository = UserRepositoryMB(db)
        role_repository = RoleRepositoryMB(db)

        user = user_repository.get_user_by_emailMB(email)

        if not user:
            print("User not found")
            return

        if not user.is_active:
            print("Cannot assign Super Admin to an inactive user")
            return

        super_admin_role = role_repository.get_role_by_codeMB(
            "super_admin"
        )

        if not super_admin_role:
            print(
                "Super Admin role not found. "
                "Run authorization seed first."
            )
            return

        role_service = RoleServiceMB(db)

        assignment = role_service.assign_role_to_userMB(
            UserRoleAssignmentCreateSchemaMB(
                user_id=user.id,
                role_id=super_admin_role.id,
                scope_type="system",
            )
        )

        print(
            f"Super Admin assigned successfully to {user.email}. "
            f"Assignment ID: {assignment.id}"
        )

    except Exception as error:
        db.rollback()
        print(f"Failed to assign Super Admin: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    assign_super_adminMB()
