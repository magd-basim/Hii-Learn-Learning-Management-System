from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app_resource.api.dependencies import get_db_sessionMB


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
def test_health_endpoint(client):

    response = client.get("/api/v1/health/")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["database"] == "connected"