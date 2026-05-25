"""
Pydantic schemas untuk regime output.
"""

from datetime import datetime
from pydantic import BaseModel

from app.core.constants import (
    BreadthState,
    BreakoutReliability,
    MarketRegime,
    VolatilityState,
)


class RegimeResponse(BaseModel):
    """Regime response untuk satu workspace."""
    workspace_id: int
    workspace_name: str
    regime: MarketRegime
    volatility_state: VolatilityState
    breadth_state: BreadthState
    breakout_reliability: BreakoutReliability
    notes: list[str]
    captured_at: datetime | None = None

    model_config = {"from_attributes": True}