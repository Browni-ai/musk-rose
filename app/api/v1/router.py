from fastapi import APIRouter

from app.api.v1.routes import ai, health, sessions

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(sessions.router)
api_router.include_router(ai.router)
