"""
Podsite — AI Podcast Generation Platform
FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create database tables. Shutdown: cleanup if needed."""
    init_db()
    yield


app = FastAPI(
    title="Podsite API",
    description="AI Podcast Generation Platform",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS configuration
ALLOWED_ORIGINS = settings.allowed_origins.split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "podsite-api"}


# ─── Router mounts ────────────────────────────────────────────

from backend.routers import sources, generate, audio  # noqa: E402
app.include_router(sources.router, tags=["Sources"])
app.include_router(generate.router, tags=["Generation"])
app.include_router(audio.router, tags=["Artifacts"])