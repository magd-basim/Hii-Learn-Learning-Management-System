from app_resource.database.database import SessionLocal
from app_resource.utils.management_permission_seed import (
    initialize_management_permissionsMB,
)


def initialize_advanced_authorization_dataMB():

    db = SessionLocal()

    try:
        return initialize_management_permissionsMB(db)

    finally:
        db.close()


if __name__ == "__main__":

    result = initialize_advanced_authorization_dataMB()
    print(result)