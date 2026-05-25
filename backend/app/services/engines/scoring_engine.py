"""
Scoring Engine.

Mengkonversi AnomalyResult menjadi satu angka: anomaly_score (0–100).
Score ini yang tampil di radar frontend sebagai indikator utama
"seberapa perlu asset ini diperhatikan sekarang".

Filosofi scoring:
- 0–30: Normal, tidak ada yang menarik
- 31–60: Perlu diperhatikan, ada sinyal awal
- 61–80: Elevated, layak untuk analisis manual
- 81–100: Extreme, prioritas tinggi untuk discretionary trader
"""

from app.core.constants import (
    AnomalyLabel,
    VolatilityState,
    RelativeStrengthLabel,
    BreakoutQuality,
)
from app.services.engines.anomaly_engine import AnomalyResult


# ── Bobot komponen (total harus 1.0) ─────────────────────────────────────────
WEIGHT_VOLUME = 0.30
WEIGHT_VOLATILITY = 0.25
WEIGHT_RELATIVE_STRENGTH = 0.20
WEIGHT_BREAKOUT = 0.25


def _score_volume(anomaly: AnomalyLabel) -> float:
    """Convert volume anomaly label ke score 0–100."""
    return {
        AnomalyLabel.NORMAL: 10.0,
        AnomalyLabel.ELEVATED: 40.0,
        AnomalyLabel.HIGH: 70.0,
        AnomalyLabel.EXTREME: 100.0,
    }.get(anomaly, 10.0)


def _score_volatility(state: VolatilityState) -> float:
    """Convert volatility state ke score 0–100."""
    return {
        VolatilityState.COMPRESSING: 30.0,
        VolatilityState.NORMAL: 10.0,
        VolatilityState.EXPANDING: 70.0,
        VolatilityState.ELEVATED: 100.0,
    }.get(state, 10.0)


def _score_relative_strength(rs: RelativeStrengthLabel) -> float:
    """Convert relative strength label ke score 0–100."""
    return {
        RelativeStrengthLabel.WEAK: 60.0,
        RelativeStrengthLabel.NEUTRAL: 20.0,
        RelativeStrengthLabel.STRONG: 80.0,
    }.get(rs, 20.0)


def _score_breakout(quality: BreakoutQuality, breakout_score: float) -> float:
    """
    Score breakout.
    Kalau tidak ada breakout (score == 0), return rendah.
    Kalau ada breakout, weight-nya dari quality label.
    """
    if breakout_score == 0.0:
        return 5.0
    return {
        BreakoutQuality.WEAK: 30.0,
        BreakoutQuality.MEDIUM: 60.0,
        BreakoutQuality.STRONG: 95.0,
    }.get(quality, 30.0)


def compute_anomaly_score(result: AnomalyResult) -> int:
    """
    Hitung composite anomaly score dari AnomalyResult.

    Formula:
        score = (volume_score * 0.30)
              + (volatility_score * 0.25)
              + (rs_score * 0.20)
              + (breakout_score * 0.25)

    Returns:
        Integer 0–100. Makin tinggi makin perlu diperhatikan.
    """
    volume_score = _score_volume(result.volume_anomaly)
    volatility_score = _score_volatility(result.volatility_state)
    rs_score = _score_relative_strength(result.relative_strength)
    breakout_score = _score_breakout(result.breakout_quality, result.breakout_score)

    composite = (
        volume_score * WEIGHT_VOLUME
        + volatility_score * WEIGHT_VOLATILITY
        + rs_score * WEIGHT_RELATIVE_STRENGTH
        + breakout_score * WEIGHT_BREAKOUT
    )

    return max(0, min(100, round(composite)))


def interpret_score(score: int) -> str:
    """
    Terjemahkan anomaly score ke human-readable interpretation.
    Dipakai untuk notes di frontend.
    """
    if score >= 81:
        return "Extreme activity — prioritas tinggi untuk analisis manual"
    elif score >= 61:
        return "Elevated activity — layak diinvestigasi"
    elif score >= 31:
        return "Sinyal awal terdeteksi — pantau lebih dekat"
    return "Kondisi normal — tidak ada yang menarik"