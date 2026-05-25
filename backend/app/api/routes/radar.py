"""
Radar routes.
Expose hasil analisis asset terbaru untuk satu workspace.
Tidak ada kalkulasi di sini — hanya baca snapshot dari DB.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.asset_snapshot import AssetSnapshot
from app.repositories.snapshot_repository import SnapshotRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.radar import AssetRadarItem, RadarResponse

router = APIRouter(prefix="/workspaces", tags=["radar"])


def _snapshot_to_item(snap: AssetSnapshot) -> AssetRadarItem:
    """Convert ORM snapshot ke Pydantic response item."""
    return AssetRadarItem(
        symbol=snap.symbol,
        anomaly_score=snap.anomaly_score,
        volume_anomaly=snap.volume_anomaly,        # type: ignore[arg-type]
        volatility_state=snap.volatility_state,    # type: ignore[arg-type]
        relative_strength=snap.relative_strength,  # type: ignore[arg-type]
        breakout_quality=snap.breakout_quality,    # type: ignore[arg-type]
        volume_zscore=snap.volume_zscore,
        atr_ratio=snap.atr_ratio,
        realized_volatility=snap.realized_volatility,
        rs_value=snap.rs_value,
        alerts=snap.alerts_list(),
        captured_at=snap.captured_at,
    )


@router.get("/{workspace_id}/radar", response_model=RadarResponse)
async def get_radar(
    workspace_id: int,
    db: AsyncSession = Depends(get_db),
) -> RadarResponse:
    """
    Ambil radar snapshot terbaru untuk workspace.

    Returns hasil analisis semua asset dalam workspace —
    anomaly score, volume, volatility, relative strength, breakout quality,
    dan alert messages.

    Kalau belum ada snapshot (pipeline belum pernah jalan),
    return 404 dengan pesan yang jelas.
    """
    ws_repo = WorkspaceRepository(db)
    workspace = await ws_repo.get_by_id(workspace_id)
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} tidak ditemukan.",
        )

    snap_repo = SnapshotRepository(db)
    snapshots = await snap_repo.get_latest_snapshots(workspace_id)

    if not snapshots:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Belum ada data untuk workspace '{workspace.name}'. "
                "Trigger pipeline dulu via POST /scheduler/run-once"
            ),
        )

    assets = sorted(
        [_snapshot_to_item(s) for s in snapshots],
        key=lambda x: x.anomaly_score,
        reverse=True,  # Asset dengan score tertinggi tampil paling atas
    )

    return RadarResponse(
        workspace_id=workspace_id,
        workspace_name=workspace.name,
        category=workspace.category,
        timeframe=workspace.timeframe,
        assets=assets,
        captured_at=assets[0].captured_at if assets else None,
    )