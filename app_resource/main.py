from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app_resource.core.config import settings
from app_resource.core.logging import setup_loggingMB
from app_resource.core.audit_middleware import AuditMiddlewareMB
from app_resource.api.router import api_router
from app_resource.api.exception_handlers import (
    business_error_handlerMB,
    value_error_handlerMB,
)
from app_resource.core.exceptions import BusinessErrorMB


setup_loggingMB(settings.DEBUG)


app = FastAPI(
    title=settings.APP_NAME,
    description="Learning Management System API",
    version="1.0.0",
)


app.add_exception_handler(
    BusinessErrorMB,
    business_error_handlerMB,
)

app.add_exception_handler(
    ValueError,
    value_error_handlerMB,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.add_middleware(AuditMiddlewareMB)


app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/")
def rootMB():

    return {
        "message": "Welcome to Hii Learn API",
    }