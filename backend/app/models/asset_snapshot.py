"""
AssetSnapshot ORM model.
Menyimpan hasil analisis per asset per waktu.
Satu baris = satu asset, satu timestamp analisis.
"""

from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AssetSnapshot(Base):
    __tablename__ = "asset_snapshots"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    workspace_id: Mapped[int] = mapped_column(sa.Integer, sa.ForeignKey("workspaces.id"), nullable=False)
    symbol: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    timeframe: Mapped[str] = mapped_column(sa.String(5), nullable=False)

    # Scores
    anomaly_score: Mapped[int] = mapped_column(sa.Integer, nullable=False)

    # Labels — disimpan sebagai string, dibaca kembali sebagai enum di schema
    volume_anomaly: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    volatility_state: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    relative_strength: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    breakout_quality: Mapped[str] = mapped_column(sa.String(20), nullable=False)

    # Raw indicator values — berguna untuk debugging dan charting
    volume_zscore: Mapped[float] = mapped_column(sa.Float, nullable=False)
    atr_ratio: Mapped[float] = mapped_column(sa.Float, nullable=False)
    realized_volatility: Mapped[float] = mapped_column(sa.Float, nullable=False)
    rs_value: Mapped[float] = mapped_column(sa.Float, nullable=False)
    breakout_score: Mapped[float] = mapped_column(sa.Float, nullable=False)

    # Alerts disimpan sebagai teks pipe-separated: "Alert 1|Alert 2"
    alerts_raw: Mapped[str] = mapped_column(sa.Text, default="")

    captured_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow, index=True
    )

    def alerts_list(self) -> list[str]:
        """Parse alerts_raw kembali ke list."""
        if not self.alerts_raw:
            return []
        return [a.strip() for a in self.alerts_raw.split("|") if a.strip()]