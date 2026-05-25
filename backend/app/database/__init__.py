"""
Database initialiser — called once at application startup.
Import semua models di sini agar SQLAlchemy tahu tabel yang perlu dibuat.
"""

from app.core.logger import logger
from app.database.base import Base
from app.database.session import engine

# Import semua models — WAJIB agar Base.metadata tahu tabel ini
from app.models import workspace, asset_snapshot, regime_snapshot  # noqa: F401


async def init_db() -> None:
    """Create all ORM-mapped tables in the target database."""
    logger.info("Initialising database …")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database ready.")