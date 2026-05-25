"""
APScheduler setup.
Satu instance scheduler dipakai oleh seluruh aplikasi.
Start dan stop dikelola oleh lifespan di main.py.
"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings
from app.core.logger import logger

# Satu instance global — import ini di main.py dan jobs.py
scheduler = AsyncIOScheduler()


def start_scheduler() -> None:
    """Start scheduler — dipanggil saat aplikasi startup."""
    if not scheduler.running:
        scheduler.start()
        logger.info(
            f"Scheduler started — interval {settings.scheduler_interval_seconds}s"
        )


def stop_scheduler() -> None:
    """Stop scheduler — dipanggil saat aplikasi shutdown."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")