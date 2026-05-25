"""
RaCoon — Radar Terminal Backend
Entry point: uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from apscheduler.triggers.interval import IntervalTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logger import logger
from app.database.init_db import init_db
from app.api.routes import health, relationships
from app.scheduler.jobs import run_radar_pipeline
from app.scheduler.scheduler import scheduler, start_scheduler, stop_scheduler

from app.api.routes import workspace          # ← tambah import ini
from app.api.routes import debug

from app.api.routes import scheduler as scheduler_route

from app.api.routes import health, workspace
from app.api.routes import radar, regime
from app.api.routes import scheduler as scheduler_route





@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup dan shutdown logic."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version} [{settings.app_env}]")

    # Init database
    await init_db()

    # Daftarkan job ke scheduler
    scheduler.add_job(
        run_radar_pipeline,
        trigger=IntervalTrigger(seconds=settings.scheduler_interval_seconds),
        id="radar_pipeline",
        name="Radar Pipeline",
        replace_existing=True,
        max_instances=1,       # Tidak boleh overlap — satu run selesai dulu
        misfire_grace_time=30, # Kalau telat 30 detik masih dijalankan
    )

    start_scheduler()
    yield

    stop_scheduler()
    logger.info(f"Shutting down {settings.app_name}")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Radar terminal backend for crypto and forex markets.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(health.router)
# Future routers added here: workspace, radar, regime, scheduler

app.include_router(workspace.router)          # ← tambah setelah health router
app.include_router(debug.router)
app.include_router(scheduler_route.router)                # ← tambah setelah workspace router

app.include_router(health.router)
app.include_router(workspace.router)
app.include_router(radar.router)
app.include_router(regime.router)
app.include_router(relationships.router)
app.include_router(scheduler_route.router)

