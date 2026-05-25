"""
Scheduler debug route.
Hanya untuk local development — trigger pipeline manual.
Jangan expose ke production.
"""

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

from app.core.config import settings
from app.core.logger import logger
from app.scheduler.jobs import run_radar_pipeline

router = APIRouter(prefix="/scheduler", tags=["scheduler"])


class RunOnceResponse(BaseModel):
    status: str
    message: str


@router.post("/run-once", response_model=RunOnceResponse)
async def run_once(background_tasks: BackgroundTasks) -> RunOnceResponse:
    """
    Trigger radar pipeline sekali secara manual.
    Pipeline berjalan di background — response langsung balik tanpa tunggu selesai.
    Hanya aktif di development mode.
    """
    if settings.app_env != "development":
        return RunOnceResponse(
            status="disabled",
            message="Manual trigger hanya tersedia di development mode",
        )

    logger.info("Manual pipeline trigger via /scheduler/run-once")
    background_tasks.add_task(run_radar_pipeline)

    return RunOnceResponse(
        status="triggered",
        message="Pipeline berjalan di background — cek logs untuk progress",
    )