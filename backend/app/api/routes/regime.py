"""
Regime routes.
Expose klasifikasi market regime terbaru untuk satu workspace.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.regime_snapshot import RegimeSnapshot
from app.repositories.snapshot_repository import SnapshotRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.regime import RegimeResponse

router = APIRouter(prefix="/workspaces", tags=["regime"])


def _snapshot_to_response(
    workspace_id: int,
    workspace_name: str,
    snap: RegimeSnapshot,
) -> RegimeResponse:
    """Convert ORM regime snapshot ke Pydantic response."""
    return RegimeResponse(
        workspace_id=workspace_id,
        workspace_name=workspace_name,
        regime=snap.regime,                             # type: ignore[arg-type]
        volatility_state=snap.volatility_state,         # type: ignore[arg-type]
        breadth_state=snap.breadth_state,               # type: ignore[arg-type]
        breakout_reliability=snap.breakout_reliability, # type: ignore[arg-type]
        notes=snap.notes_list(),
        captured_at=snap.captured_at,
    )


@router.get("/{workspace_id}/regime", response_model=RegimeResponse)
async def get_regime(
    workspace_id: int,
    db: AsyncSession = Depends(get_db),
) -> RegimeResponse:
    """
    Ambil regime snapshot terbaru untuk workspace.

    Returns klasifikasi kondisi market secara keseluruhan —
    regime label, volatility state, breadth state,
    breakout reliability, dan notes untuk discretionary trader.
    """
    ws_repo = WorkspaceRepository(db)
    workspace = await ws_repo.get_by_id(workspace_id)
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} tidak ditemukan.",
        )

    snap_repo = SnapshotRepository(db)
    snap = await snap_repo.get_latest_regime(workspace_id)

    if not snap:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Belum ada regime data untuk workspace '{workspace.name}'. "
                "Trigger pipeline dulu via POST /scheduler/run-once"
            ),
        )

    return _snapshot_to_response(workspace.id, workspace.name, snap)