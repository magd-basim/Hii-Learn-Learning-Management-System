from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app_resource.database.database import get_db_sessionMB


router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
def health_check(
    db: Session = Depends(get_db_sessionMB)
):

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )