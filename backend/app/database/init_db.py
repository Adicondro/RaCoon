"""
Database initialiser — called once at application startup.
Creates all tables that don't yet exist. Safe to call repeatedly.
"""

from app.core.logger import logger
from app.database.base import Base
from app.database.session import engine


async def init_db() -> None:
    """Create all ORM-mapped tables in the target database."""
    logger.info("Initialising database …")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database ready.")
