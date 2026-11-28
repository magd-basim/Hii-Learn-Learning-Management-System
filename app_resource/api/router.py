from fastapi import APIRouter
from app_resource.api.v1.endpoints import ( health,auth, users)
api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
