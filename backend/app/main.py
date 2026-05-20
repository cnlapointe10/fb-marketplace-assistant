from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.routers import analyses, exports, items, listings, photos, queue


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    for subdir in ("uploads", "exports", "processed"):
        Path(settings.storage_root, subdir).mkdir(parents=True, exist_ok=True)
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    # Ensure storage root exists before mounting static files
    Path(settings.storage_root).mkdir(parents=True, exist_ok=True)

    app = FastAPI(
        title="FB Marketplace Assistant",
        description="AI-powered Facebook Marketplace listing system",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url, "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount(
        "/api/v1/files",
        StaticFiles(directory=settings.storage_root),
        name="files",
    )

    app.include_router(items.router, prefix="/api/v1")
    app.include_router(photos.router, prefix="/api/v1")
    app.include_router(listings.router, prefix="/api/v1")
    app.include_router(analyses.router, prefix="/api/v1")
    app.include_router(exports.router, prefix="/api/v1")
    app.include_router(queue.router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    async def health_check():
        return {"status": "ok"}

    return app


app = create_app()
