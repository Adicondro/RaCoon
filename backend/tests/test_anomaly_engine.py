"""Tests untuk anomaly engine."""

import pytest

from app.core.constants import (
    AnomalyLabel,
    VolatilityState,
    RelativeStrengthLabel,
    BreakoutQuality,
)
from app.services.engines.anomaly_engine import (
    classify_volume_anomaly,
    classify_volatility_state,
    classify_relative_strength,
    classify_breakout_quality,
    build_alerts,
    run_anomaly_engine,
)


# ── Classify functions ────────────────────────────────────────────────────────

def test_classify_volume_normal():
    assert classify_volume_anomaly(0.5) == AnomalyLabel.NORMAL

def test_classify_volume_elevated():
    assert classify_volume_anomaly(1.5) == AnomalyLabel.ELEVATED

def test_classify_volume_high():
    assert classify_volume_anomaly(2.5) == AnomalyLabel.HIGH

def test_classify_volume_extreme():
    assert classify_volume_anomaly(3.5) == AnomalyLabel.EXTREME


def test_classify_volatility_compressing():
    assert classify_volatility_state(0.5) == VolatilityState.COMPRESSING

def test_classify_volatility_normal():
    assert classify_volatility_state(1.0) == VolatilityState.NORMAL

def test_classify_volatility_expanding():
    assert classify_volatility_state(1.3) == VolatilityState.EXPANDING

def test_classify_volatility_elevated():
    assert classify_volatility_state(2.0) == VolatilityState.ELEVATED


def test_classify_rs_weak():
    assert classify_relative_strength(-5.0) == RelativeStrengthLabel.WEAK

def test_classify_rs_neutral():
    assert classify_relative_strength(0.0) == RelativeStrengthLabel.NEUTRAL

def test_classify_rs_strong():
    assert classify_relative_strength(5.0) == RelativeStrengthLabel.STRONG


def test_classify_breakout_weak():
    assert classify_breakout_quality(20.0) == BreakoutQuality.WEAK

def test_classify_breakout_medium():
    assert classify_breakout_quality(50.0) == BreakoutQuality.MEDIUM

def test_classify_breakout_strong():
    assert classify_breakout_quality(80.0) == BreakoutQuality.STRONG


# ── Alerts ───────────────────────────────────────────────────────────────────

def test_alerts_generated_for_extreme_volume():
    alerts = build_alerts(
        symbol="BTCUSDT",
        volume_zscore=3.5,
        volume_anomaly=AnomalyLabel.EXTREME,
        volatility_state=VolatilityState.NORMAL,
        relative_strength=RelativeStrengthLabel.NEUTRAL,
        breakout_quality=BreakoutQuality.WEAK,
        breakout_score=0.0,
    )
    assert any("extreme" in a.lower() for a in alerts)


def test_no_alerts_for_normal_conditions():
    alerts = build_alerts(
        symbol="ETHUSDT",
        volume_zscore=0.3,
        volume_anomaly=AnomalyLabel.NORMAL,
        volatility_state=VolatilityState.NORMAL,
        relative_strength=RelativeStrengthLabel.NEUTRAL,
        breakout_quality=BreakoutQuality.WEAK,
        breakout_score=0.0,
    )
    assert len(alerts) == 0


# ── Full engine run ───────────────────────────────────────────────────────────

def test_run_anomaly_engine_returns_result():
    result = run_anomaly_engine(
        symbol="BTCUSDT",
        volume_zscore=2.5,
        atr_ratio=1.4,
        realized_volatility=0.45,
        rs_value=3.0,
        breakout_result={"quality_score": 70.0, "price_breakout": 1.0},
    )
    assert result.symbol == "BTCUSDT"
    assert result.volume_anomaly == AnomalyLabel.HIGH
    assert result.volatility_state == VolatilityState.EXPANDING
    assert result.relative_strength == RelativeStrengthLabel.STRONG
    assert result.breakout_quality == BreakoutQuality.STRONG
    assert len(result.alerts) > 0


def test_run_anomaly_engine_normal_market():
    result = run_anomaly_engine(
        symbol="SOLUSDT",
        volume_zscore=0.2,
        atr_ratio=0.9,
        realized_volatility=0.20,
        rs_value=0.5,
        breakout_result={"quality_score": 0.0, "price_breakout": 0.0},
    )
    assert result.volume_anomaly == AnomalyLabel.NORMAL
    assert result.volatility_state == VolatilityState.NORMAL
    assert result.alerts == []