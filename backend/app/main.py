from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import (
    routes_alerts,
    routes_analytics,
    routes_dashboard,
    routes_health,
    routes_reports,
    routes_settings,
    routes_vehicles,
    routes_videos,
    routes_violations,
    routes_zones,
)
from app.core.config import configure_logging, settings
from app.database.seed import seed_demo_database
from app.database.session import SessionLocal, init_db
from app.services.settings_service import ensure_default_settings

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.ensure_directories()
    init_db()
    db = SessionLocal()
    try:
        ensure_default_settings(db)
        if settings.seed_demo_data:
            seeded = seed_demo_database(db, force=False)
            if seeded:
                logger.info("Seeded initial DEMO DATA dataset into SQLite.")
    finally:
        db.close()
    logger.info("%s v%s backend ready.", settings.app_name, settings.app_version)
    yield


app = FastAPI(
    title="RuralGuard AI API",
    version=settings.app_version,
    description=(
        "REST API for RuralGuard AI — an AI-powered rural road speed monitoring and "
        "safety decision-support prototype using OpenCV, Ultralytics YOLO, and ByteTrack."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled server exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected internal server error occurred.",
            "error_type": type(exc).__name__,
        },
    )


api_prefix = settings.api_prefix
app.include_router(routes_health.router, prefix=api_prefix)
app.include_router(routes_dashboard.router, prefix=api_prefix)
app.include_router(routes_videos.router, prefix=api_prefix)
app.include_router(routes_vehicles.router, prefix=api_prefix)
app.include_router(routes_violations.router, prefix=api_prefix)
app.include_router(routes_zones.router, prefix=api_prefix)
app.include_router(routes_analytics.router, prefix=api_prefix)
app.include_router(routes_alerts.router, prefix=api_prefix)
app.include_router(routes_settings.router, prefix=api_prefix)
app.include_router(routes_reports.router, prefix=api_prefix)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "tagline": "Predict Risk. Control Speed. Save Lives.",
        "docs": "/docs",
        "health": f"{api_prefix}/health",
    }
