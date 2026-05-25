"""
Snapshot repository.
Semua DB queries untuk asset_snapshots dan regime_snapshots ada di sini.
Services panggil ini — routes tidak boleh menyentuh DB langsung.
"""

import sqlalchemy as sa
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.asset_snapshot import AssetSnapshot
from app.models.regime_snapshot import RegimeSnapshot
from app.services.engines.anomaly_engine import AnomalyResult
from app.services.engines.regime_engine import RegimeResult
from app.services.engines.scoring_engine import compute_anomaly_score


class SnapshotRepository:

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Asset Snapshots ───────────────────────────────────────────────────────

    async def save_asset_snapshots(
        self,
        workspace_id: int,
        timeframe: str,
        results: list[AnomalyResult],
    ) -> list[AssetSnapshot]:
        """
        Simpan list AnomalyResult sebagai AssetSnapshot rows.
        Dipanggil oleh scheduler setelah engine selesai.
        """
        snapshots = []
        captured_at = datetime.utcnow()

        for result in results:
            score = compute_anomaly_score(result)
            snapshot = AssetSnapshot(
                workspace_id=workspace_id,
                symbol=result.symbol,
                timeframe=timeframe,
                anomaly_score=score,
                volume_anomaly=result.volume_anomaly.value,
                volatility_state=result.volatility_state.value,
                relative_strength=result.relative_strength.value,
                breakout_quality=result.breakout_quality.value,
                volume_zscore=round(result.volume_zscore, 4),
                atr_ratio=round(result.atr_ratio, 4),
                realized_volatility=round(result.realized_volatility, 4),
                rs_value=round(result.rs_value, 4),
                breakout_score=round(result.breakout_score, 4),
                alerts_raw="|".join(result.alerts),
                captured_at=captured_at,
            )
            self.db.add(snapshot)
            snapshots.append(snapshot)

        await self.db.commit()
        return snapshots

    async def get_latest_snapshots(
        self, workspace_id: int
    ) -> list[AssetSnapshot]:
        """
        Ambil snapshot terbaru per symbol untuk workspace ini.
        Dipakai oleh radar route untuk tampilkan data terkini.
        """
        # Subquery: captured_at maksimum untuk workspace ini
        subq = (
            select(
                AssetSnapshot.symbol,
                AssetSnapshot.workspace_id,
                sa.func.max(AssetSnapshot.captured_at).label("max_captured"),
            )
            .where(AssetSnapshot.workspace_id == workspace_id)
            .group_by(AssetSnapshot.symbol, AssetSnapshot.workspace_id)
            .subquery()
        )

        stmt = select(AssetSnapshot).join(
            subq,
            sa.and_(
                AssetSnapshot.symbol == subq.c.symbol,
                AssetSnapshot.workspace_id == subq.c.workspace_id,
                AssetSnapshot.captured_at == subq.c.max_captured,
            ),
        )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # ── Regime Snapshots ──────────────────────────────────────────────────────

    async def save_regime_snapshot(
        self,
        workspace_id: int,
        result: RegimeResult,
    ) -> RegimeSnapshot:
        """
        Simpan RegimeResult sebagai RegimeSnapshot row.
        Dipanggil oleh scheduler setelah regime engine selesai.
        """
        snapshot = RegimeSnapshot(
            workspace_id=workspace_id,
            regime=result.regime.value,
            volatility_state=result.volatility_state.value,
            breadth_state=result.breadth_state.value,
            breakout_reliability=result.breakout_reliability.value,
            notes_raw="|".join(result.notes),
            captured_at=datetime.utcnow(),
        )
        self.db.add(snapshot)
        await self.db.commit()
        await self.db.refresh(snapshot)
        return snapshot

    async def get_latest_regime(
        self, workspace_id: int
    ) -> RegimeSnapshot | None:
        """
        Ambil regime snapshot terbaru untuk workspace ini.
        Dipakai oleh regime route.
        """
        stmt = (
            select(RegimeSnapshot)
            .where(RegimeSnapshot.workspace_id == workspace_id)
            .order_by(desc(RegimeSnapshot.captured_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()