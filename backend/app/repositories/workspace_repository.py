"""
Workspace repository — all DB queries for workspaces live here.
Services call this; routes never touch the DB directly.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.workspace import Workspace
from app.schemas.workspace import WorkspaceCreate


class WorkspaceRepository:

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_all(self) -> list[Workspace]:
        result = await self.db.execute(select(Workspace).where(Workspace.is_active == True))
        return list(result.scalars().all())

    async def get_by_id(self, workspace_id: int) -> Workspace | None:
        result = await self.db.execute(
            select(Workspace).where(Workspace.id == workspace_id, Workspace.is_active == True)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Workspace | None:
        result = await self.db.execute(
            select(Workspace).where(Workspace.name == name)
        )
        return result.scalar_one_or_none()

    async def create(self, payload: WorkspaceCreate) -> Workspace:
        workspace = Workspace(
            name=payload.name,
            category=payload.category.value,
            timeframe=payload.timeframe.value,
            symbols=",".join(payload.symbols),
        )
        self.db.add(workspace)
        await self.db.commit()
        await self.db.refresh(workspace)
        return workspace