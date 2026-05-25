"""Tests untuk scoring engine."""

import pytest

from app.core.constants import (
    AnomalyLabel,
    VolatilityState,
    RelativeStrengthLabel,
    BreakoutQuality,
)
from app.services.engines.anomaly_engine import AnomalyResult
from app.services.engines.scoring_engine import compute_anomaly_score, interpret_score


def _make_result(
    volume_anomaly=AnomalyLabel.NORMAL,
    volatility_state=VolatilityState.NORMAL,
    relative_strength=RelativeStrengthLabel.NEUTRAL,
    breakout_quality=BreakoutQuality.WEAK,
    breakout_score=0.0,
) -> AnomalyResult:
    """Helper: buat AnomalyResult dengan default normal."""
    return AnomalyResult(
        symbol="BTCUSDT",
        volume_anomaly=volume_anomaly,
        volatility_state=volatility_state,
        relative_strength=relative_strength,
        breakout_quality=breakout_quality,
        volume_zscore=0.0,
        atr_ratio=1.0,
        realized_volatility=0.2,
        rs_value=0.0,
        breakout_score=breakout_score,
        alerts=[],
    )


def test_normal_market_score_is_low():
    result = _make_result()
    score = compute_anomaly_score(result)
    assert score < 31, f"Normal market score seharusnya < 31, got {score}"


def test_extreme_conditions_score_is_high():
    result = _make_result(
        volume_anomaly=AnomalyLabel.EXTREME,
        volatility_state=VolatilityState.ELEVATED,
        relative_strength=RelativeStrengthLabel.STRONG,
        breakout_quality=BreakoutQuality.STRONG,
        breakout_score=90.0,
    )
    score = compute_anomaly_score(result)
    assert score >= 81, f"Extreme conditions score seharusnya >= 81, got {score}"


def test_score_is_bounded_0_to_100():
    result = _make_result(
        volume_anomaly=AnomalyLabel.EXTREME,
        volatility_state=VolatilityState.ELEVATED,
    )
    score = compute_anomaly_score(result)
    assert 0 <= score <= 100


def test_interpret_score_extreme():
    assert "Extreme" in interpret_score(85)

def test_interpret_score_elevated():
    assert "Elevated" in interpret_score(70)

def test_interpret_score_normal():
    assert "normal" in interpret_score(15).lower()