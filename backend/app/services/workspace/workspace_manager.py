"""
Workspace service — business rules sit here, not in the route.
Raises HTTPException so routes stay thin.
"""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.workspace import WorkspaceCreate, WorkspaceResponse
from app.models.workspace import Workspace


def _to_response(ws: Workspace) -> WorkspaceResponse:
    return WorkspaceResponse(
        id=ws.id,
        name=ws.name,
        category=ws.category,       # type: ignore[arg-type]
        timeframe=ws.timeframe,     # type: ignore[arg-type]
        symbols=ws.symbols_list(),
        is_active=ws.is_active,
        created_at=ws.created_at,
        updated_at=ws.updated_at,
    )


class WorkspaceManager:

    def __init__(self, db: AsyncSession) -> None:
        self.repo = WorkspaceRepository(db)

    async def list_workspaces(self) -> list[WorkspaceResponse]:
        rows = await self.repo.get_all()
        return [_to_response(w) for w in rows]

    async def create_workspace(self, payload: WorkspaceCreate) -> WorkspaceResponse:
        existing = await self.repo.get_by_name(payload.name)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Workspace '{payload.name}' already exists.",
            )
        ws = await self.repo.create(payload)
        return _to_response(ws)

    async def get_workspace_or_404(self, workspace_id: int) -> WorkspaceResponse:
        ws = await self.repo.get_by_id(workspace_id)
        if not ws:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace {workspace_id} not found.",
            )
        return _to_response(ws)