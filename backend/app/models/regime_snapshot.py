"""
RegimeSnapshot ORM model.
Menyimpan hasil klasifikasi regime per workspace per waktu.
Satu baris = satu workspace, satu timestamp analisis.
"""

from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class RegimeSnapshot(Base):
    __tablename__ = "regime_snapshots"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[int] = mapped_column(sa.Integer, sa.ForeignKey("workspaces.id"), nullable=False)

    # Labels
    regime: Mapped[str] = mapped_column(sa.String(30), nullable=False)
    volatility_state: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    breadth_state: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    breakout_reliability: Mapped[str] = mapped_column(sa.String(20), nullable=False)

    # Notes disimpan pipe-separated
    notes_raw: Mapped[str] = mapped_column(sa.Text, default="")

    captured_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow, index=True
    )

    def notes_list(self) -> list[str]:
        """Parse notes_raw kembali ke list."""
        if not self.notes_raw:
            return []
        return [n.strip() for n in self.notes_raw.split("|") if n.strip()]