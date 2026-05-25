"""
Anomaly Engine.

Mengkonversi raw indicator values menjadi labeled behavioral signals.
Input: angka dari indicator modules.
Output: AnomalyResult — label + alert messages untuk frontend.

Tidak ada HTTP, tidak ada DB di sini.
Semua fungsi pure dan testable.
"""

from dataclasses import dataclass, field

from app.core.constants import (
    AnomalyLabel,
    VolatilityState,
    RelativeStrengthLabel,
    BreakoutQuality,
)


@dataclass
class AnomalyResult:
    """
    Hasil analisis anomaly untuk satu asset.
    Semua field sudah dalam bentuk label — siap kirim ke frontend.
    """
    symbol: str
    volume_anomaly: AnomalyLabel
    volatility_state: VolatilityState
    relative_strength: RelativeStrengthLabel
    breakout_quality: BreakoutQuality
    volume_zscore: float
    atr_ratio: float
    realized_volatility: float
    rs_value: float
    breakout_score: float
    alerts: list[str] = field(default_factory=list)


def classify_volume_anomaly(zscore: float) -> AnomalyLabel:
    """
    Klasifikasi volume berdasarkan Z-Score.

    Threshold:
        < 1.0  → NORMAL
        1.0–2.0 → ELEVATED
        2.0–3.0 → HIGH
        > 3.0  → EXTREME
    """
    if zscore >= 3.0:
        return AnomalyLabel.EXTREME
    elif zscore >= 2.0:
        return AnomalyLabel.HIGH
    elif zscore >= 1.0:
        return AnomalyLabel.ELEVATED
    return AnomalyLabel.NORMAL


def classify_volatility_state(atr_ratio: float) -> VolatilityState:
    """
    Klasifikasi kondisi volatility berdasarkan ATR ratio.

    ATR ratio = current ATR / mean historical ATR.

    Threshold:
        < 0.7  → COMPRESSING
        0.7–1.1 → NORMAL
        1.1–1.5 → EXPANDING
        > 1.5  → ELEVATED
    """
    if atr_ratio > 1.5:
        return VolatilityState.ELEVATED
    elif atr_ratio > 1.1:
        return VolatilityState.EXPANDING
    elif atr_ratio < 0.7:
        return VolatilityState.COMPRESSING
    return VolatilityState.NORMAL


def classify_relative_strength(rs_value: float) -> RelativeStrengthLabel:
    """
    Klasifikasi relative strength asset vs benchmark.

    rs_value = return_asset - return_benchmark (dalam persen).

    Threshold:
        < -2.0 → WEAK
        -2.0–2.0 → NEUTRAL
        > 2.0  → STRONG
    """
    if rs_value > 2.0:
        return RelativeStrengthLabel.STRONG
    elif rs_value < -2.0:
        return RelativeStrengthLabel.WEAK
    return RelativeStrengthLabel.NEUTRAL


def classify_breakout_quality(quality_score: float) -> BreakoutQuality:
    """
    Klasifikasi kualitas breakout dari composite score.

    Threshold:
        < 33  → WEAK
        33–66 → MEDIUM
        > 66  → STRONG
    """
    if quality_score >= 66.0:
        return BreakoutQuality.STRONG
    elif quality_score >= 33.0:
        return BreakoutQuality.MEDIUM
    return BreakoutQuality.WEAK


def build_alerts(
    symbol: str,
    volume_zscore: float,
    volume_anomaly: AnomalyLabel,
    volatility_state: VolatilityState,
    relative_strength: RelativeStrengthLabel,
    breakout_quality: BreakoutQuality,
    breakout_score: float,
) -> list[str]:
    """
    Generate human-readable alert messages berdasarkan kondisi yang terdeteksi.
    Hanya generate alert untuk kondisi yang notable — tidak spam semua kondisi.
    """
    alerts = []

    if volume_anomaly == AnomalyLabel.EXTREME:
        alerts.append(
            f"{symbol}: Volume {volume_zscore:.1f}σ di atas normal — extreme activity"
        )
    elif volume_anomaly == AnomalyLabel.HIGH:
        alerts.append(
            f"{symbol}: Volume {volume_zscore:.1f}σ di atas normal"
        )
    elif volume_anomaly == AnomalyLabel.ELEVATED:
        alerts.append(
            f"{symbol}: Volume sedikit elevated ({volume_zscore:.1f}σ)"
        )

    if volatility_state == VolatilityState.ELEVATED:
        alerts.append(f"{symbol}: Volatility sangat elevated — hati-hati sizing")
    elif volatility_state == VolatilityState.EXPANDING:
        alerts.append(f"{symbol}: Volatility sedang expanding")
    elif volatility_state == VolatilityState.COMPRESSING:
        alerts.append(f"{symbol}: Volatility compressing — kemungkinan breakout incoming")

    if relative_strength == RelativeStrengthLabel.STRONG:
        alerts.append(f"{symbol}: Leading benchmark — relative strength positif")
    elif relative_strength == RelativeStrengthLabel.WEAK:
        alerts.append(f"{symbol}: Lagging benchmark — relative strength negatif")

    if breakout_quality == BreakoutQuality.STRONG and breakout_score > 0:
        alerts.append(f"{symbol}: Breakout berkualitas tinggi terdeteksi")
    elif breakout_quality == BreakoutQuality.MEDIUM and breakout_score > 0:
        alerts.append(f"{symbol}: Breakout terdeteksi, kualitas medium")

    return alerts


def run_anomaly_engine(
    symbol: str,
    volume_zscore: float,
    atr_ratio: float,
    realized_volatility: float,
    rs_value: float,
    breakout_result: dict,
) -> AnomalyResult:
    """
    Entry point utama anomaly engine.

    Terima semua raw indicator values, klasifikasikan, generate alerts,
    return AnomalyResult lengkap.

    Args:
        symbol: nama asset, e.g., "BTCUSDT"
        volume_zscore: dari compute_volume_zscore()
        atr_ratio: dari compute_atr_ratio()
        realized_volatility: dari compute_realized_volatility()
        rs_value: dari compute_relative_strength()
        breakout_result: dict dari compute_breakout_quality()

    Returns:
        AnomalyResult lengkap siap dikirim ke scoring engine.
    """
    volume_anomaly = classify_volume_anomaly(volume_zscore)
    volatility_state = classify_volatility_state(atr_ratio)
    relative_strength = classify_relative_strength(rs_value)
    breakout_score = breakout_result.get("quality_score", 0.0)
    breakout_quality = classify_breakout_quality(breakout_score)

    alerts = build_alerts(
        symbol=symbol,
        volume_zscore=volume_zscore,
        volume_anomaly=volume_anomaly,
        volatility_state=volatility_state,
        relative_strength=relative_strength,
        breakout_quality=breakout_quality,
        breakout_score=breakout_score,
    )

    return AnomalyResult(
        symbol=symbol,
        volume_anomaly=volume_anomaly,
        volatility_state=volatility_state,
        relative_strength=relative_strength,
        breakout_quality=breakout_quality,
        volume_zscore=volume_zscore,
        atr_ratio=atr_ratio,
        realized_volatility=realized_volatility,
        rs_value=rs_value,
        breakout_score=breakout_score,
        alerts=alerts,
    )