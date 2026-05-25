from fastapi import APIRouter, Response

from app.core.database import get_db

router = APIRouter(tags=["health"])


async def _health_payload() -> dict:
    try:
        await get_db().command("ping")
        db_ok = True
    except Exception:
        db_ok = False
    return {"status": "ok" if db_ok else "degraded", "database": db_ok}


@router.get("/health")
async def health() -> dict:
    return await _health_payload()


@router.head("/health")
async def health_head() -> Response:
    return Response(status_code=200)
