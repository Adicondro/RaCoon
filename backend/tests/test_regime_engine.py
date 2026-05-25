"""
Tests untuk regime engine.
Setiap test mensimulasikan kondisi market yang berbeda
dan verifikasi bahwa regime engine mengklasifikasi dengan benar.
"""

import pytest

from app.core.constants import (
    AnomalyLabel,
    BreadthState,
    BreakoutQuality,
    BreakoutReliability,
    MarketRegime,
    RelativeStrengthLabel,
    VolatilityState,
)
from app.services.engines.anomaly_engine import AnomalyResult
from app.services.engines.regime_engine import (
    classify_aggregate_volatility,
    classify_breakout_reliability,
    classify_market_breadth,
    classify_regime,
    run_regime_engine,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_result(
    symbol: str = "BTCUSDT",
    volume_anomaly: AnomalyLabel = AnomalyLabel.NORMAL,
    volatility_state: VolatilityState = VolatilityState.NORMAL,
    relative_strength: RelativeStrengthLabel = RelativeStrengthLabel.NEUTRAL,
    breakout_quality: BreakoutQuality = BreakoutQuality.WEAK,
) -> AnomalyResult:
    return AnomalyResult(
        symbol=symbol,
        volume_anomaly=volume_anomaly,
        volatility_state=volatility_state,
        relative_strength=relative_strength,
        breakout_quality=breakout_quality,
        volume_zscore=0.0,
        atr_ratio=1.0,
        realized_volatility=0.2,
        rs_value=0.0,
        breakout_score=0.0,
        alerts=[],
    )


# ── Breadth tests ─────────────────────────────────────────────────────────────

def test_breadth_strong_when_majority_leading():
    results = [
        _make_result("BTCUSDT", relative_strength=RelativeStrengthLabel.STRONG),
        _make_result("ETHUSDT", relative_strength=RelativeStrengthLabel.STRONG),
        _make_result("SOLUSDT", relative_strength=RelativeStrengthLabel.NEUTRAL),
    ]
    assert classify_market_breadth(results) == BreadthState.STRONG


def test_breadth_weak_when_none_leading():
    results = [
        _make_result("BTCUSDT", relative_strength=RelativeStrengthLabel.WEAK),
        _make_result("ETHUSDT", relative_strength=RelativeStrengthLabel.NEUTRAL),
        _make_result("SOLUSDT", relative_strength=RelativeStrengthLabel.WEAK),
    ]
    assert classify_market_breadth(results) == BreadthState.WEAK


def test_breadth_mixed():
    results = [
        _make_result("BTCUSDT", relative_strength=RelativeStrengthLabel.STRONG),
        _make_result("ETHUSDT", relative_strength=RelativeStrengthLabel.WEAK),
        _make_result("SOLUSDT", relative_strength=RelativeStrengthLabel.NEUTRAL),
    ]
    assert classify_market_breadth(results) == BreadthState.MIXED


def test_breadth_empty_list():
    assert classify_market_breadth([]) == BreadthState.WEAK


# ── Aggregate volatility tests ───────────────────────────