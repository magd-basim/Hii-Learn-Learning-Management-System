from fastapi import FastAPI
from app_resource.core.config import settings
from app_resource.api.router import api_router
from app_resource.core.logging import setup_loggingMB
from app_resource.api.exception_handlers import business_error_handler
from app_resource.core.exceptions import BusinessErrorMB
from fastapi.middleware.cors import CORSMiddleware

setup_loggingMB(settings.DEBUG)

app = FastAPI(
    title=settings.APP_NAME,
    description="Learning Management System API",
    version="1.0.0"
)

app.add_exception_handler(
    BusinessErrorMB,
    business_error_handler   # type: ignore[arg-type]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(
    api_router,
    prefix="/api/v1"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Hii Learn API"
    }
