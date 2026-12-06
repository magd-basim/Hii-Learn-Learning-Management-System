from fastapi import APIRouter
from app_resource.api.v1.endpoints import (health,auth,users,email_verification,password_reset, external_auth, two_factor
                                           , sessions, roles, permissions
                                           ,  audit_logs)


api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(email_verification.router)
api_router.include_router(password_reset.router)
api_router.include_router(external_auth.router)
api_router.include_router(two_factor.router)
api_router.include_router(sessions.router)
api_router.include_router(roles.router)
api_router.include_router(permissions.router)
api_router.include_router(audit_logs.router)