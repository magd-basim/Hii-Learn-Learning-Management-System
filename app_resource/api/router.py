
from fastapi import APIRouter

from app_resource.api.v1.endpoints import (health,auth,users,email_verification,password_reset)


api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(email_verification.router)
api_router.include_router(password_reset.router)
