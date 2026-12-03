from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from src.db.connection import SessionDep

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
@router.get("/")
def health_check(session: SessionDep):
    """Lightweight health check verifying API and PostgreSQL/Neon readiness."""
    try:
        session.exec(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "unavailable", "database": "disconnected"},
        )
