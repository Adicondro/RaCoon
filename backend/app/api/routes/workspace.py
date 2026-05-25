"""
Workspace routes — HTTP only.
No business logic, no DB queries, no quant math here.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.workspace import WorkspaceCreate, WorkspaceResponse
from app.services.workspace.workspace_manager import WorkspaceManager

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


def _manager(db: AsyncSession = Depends(get_db)) -> WorkspaceManager:
    return WorkspaceManager(db)


@router.get("", response_model=list[WorkspaceResponse])
async def list_workspaces(manager: WorkspaceManager = Depends(_manager)):
    """Return all active workspaces."""
    return await manager.list_workspaces()


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    payload: WorkspaceCreate,
    manager: WorkspaceManager = Depends(_manager),
):
    """Create a new workspace with a named set of symbols."""
    return await manager.create_workspace(payload)


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(workspace_id: int, manager: WorkspaceManager = Depends(_manager)):
    """Get a single workspace by ID."""
    return await manager.get_workspace_or_404(workspace_id)