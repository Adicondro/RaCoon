"""
Pydantic schemas untuk radar output.
Ini yang dikirim ke frontend — bukan ORM model langsung.
"""

from datetime import datetime
from pydantic import BaseModel

from app.core.constants import (
    AnomalyLabel,
    VolatilityState,
    RelativeStrengthLabel,
    BreakoutQuality,
)


class AssetRadarItem(BaseModel):
    """Hasil analisis satu asset — satu baris di radar table frontend."""
    symbol: str
    anomaly_score: int
    volume_anomaly: AnomalyLabel
    volatility_state: VolatilityState
    relative_strength: RelativeStrengthLabel
    breakout_quality: BreakoutQuality
    volume_zscore: float
    atr_ratio: float
    realized_volatility: float
    rs_value: float
    alerts: list[str]
    captured_at: datetime

    model_config = {"from_attributes": True}


class RadarResponse(BaseModel):
    """Full radar response untuk satu workspace."""
    workspace_id: int
    workspace_name: str
    category: str
    timeframe: str
    assets: list[AssetRadarItem]
    captured_at: datetime | None = None