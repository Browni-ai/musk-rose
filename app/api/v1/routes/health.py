from fastapi import APIRouter

from app.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    try:
        await get_db().command("ping")
        db_ok = True
    except Exception:
        db_ok = False
    return {"status": "ok" if db_ok else "degraded", "database": db_ok}
