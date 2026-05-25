"""
Workspace ORM model.
A workspace groups a set of assets under one named radar view.
"""

from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.core.constants import AssetCategory, Timeframe


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(sa.String(100), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(sa.String(20), nullable=False)  # AssetCategory
    timeframe: Mapped[str] = mapped_column(sa.String(5), nullable=False)  # Timeframe
    symbols: Mapped[str] = mapped_column(sa.Text, nullable=False)          # comma-separated
    is_active: Mapped[bool] = mapped_column(sa.Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def symbols_list(self) -> list[str]:
        """Return symbols as a clean Python list."""
        return [s.strip() for s in self.symbols.split(",") if s.strip()]