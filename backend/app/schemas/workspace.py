"""
Pydantic schemas for Workspace request and response.
Controllers hanya boleh menyentuh schemas ini, bukan ORM model langsung.
"""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.core.constants import AssetCategory, Timeframe


class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: AssetCategory
    timeframe: Timeframe
    symbols: list[str] = Field(..., min_length=1)

    @field_validator("symbols")
    @classmethod
    def symbols_not_empty(cls, v: list[str]) -> list[str]:
        cleaned = [s.strip().upper() for s in v if s.strip()]
        if not cleaned:
            raise ValueError("symbols list must contain at least one valid symbol")
        return cleaned


class WorkspaceResponse(BaseModel):
    id: int
    name: str
    category: AssetCategory
    timeframe: Timeframe
    symbols: list[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}