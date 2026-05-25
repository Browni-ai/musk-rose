from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import close_db, ensure_indexes

ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "Musk&Rose.html"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await ensure_indexes()
    yield
    await close_db()


app = FastAPI(title="Musk & Rose API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def serve_app() -> FileResponse:
    return FileResponse(HTML_FILE, media_type="text/html")


if HTML_FILE.parent.exists():
    app.mount("/static", StaticFiles(directory=str(HTML_FILE.parent)), name="static")
