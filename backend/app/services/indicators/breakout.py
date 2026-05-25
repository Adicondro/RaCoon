"""
Breakout Quality indicator.

Mengukur apakah breakout dari range terjadi dengan konfirmasi volume
dan range candle yang meyakinkan, atau hanya breakout palsu (fakeout).
"""

import pandas as pd

from app.services.indicators.volume import compute_volume_zscore


def compute_breakout_quality(
    df: pd.DataFrame,
    lookback: int = 20,
    volume_window: int = 20,
) -> dict[str, float]:
    """
    Evaluasi kualitas breakout dari candle terakhir.

    Tiga komponen yang dievaluasi:
    1. Price breakout: apakah close menembus high/low N candle sebelumnya?
    2. Volume confirmation: apakah volume breakout di atas rata-rata?
    3. Candle body ratio: seberapa besar body vs total range (conviction)?

    Args:
        df: DataFrame OHLCV dengan index datetime, oldest first.
        lookback: periode untuk menentukan range breakout (default 20).
        volume_window: window untuk volume Z-Score (default 20).

    Returns:
        Dict dengan keys:
            - price_breakout: 1.0 (breakout up), -1.0 (breakdown), 0.0 (none)
            - volume_zscore: Z-Score volume candle terakhir
            - body_ratio: 0.0 – 1.0, makin tinggi makin decisive
            - quality_score: 0.0 – 100.0, composite score
    """
    min_required = max(lookback, volume_window) + 1
    if len(df) < min_required:
        raise ValueError(
            f"Need at least {min_required} candles, got {len(df)}"
        )

    # ── 1. Price breakout ────────────────────────────────────────────────────
    recent = df.iloc[-(lookback + 1):-1]
    last = df.iloc[-1]

    range_high = recent["high"].max()
    range_low = recent["low"].min()

    if last["close"] > range_high:
        price_breakout = 1.0
    elif last["close"] < range_low:
        price_breakout = -1.0
    else:
        price_breakout = 0.0

    # ── 2. Volume confirmation ───────────────────────────────────────────────
    volume_zscore = compute_volume_zscore(df, window=volume_window)

    # ── 3. Body ratio (conviction) ───────────────────────────────────────────
    candle_range = last["high"] - last["low"]
    body = abs(last["close"] - last["open"])
    body_ratio = float(body / candle_range) if candle_range > 0 else 0.0

    # ── 4. Composite quality score (0 – 100) ─────────────────────────────────
    # Hanya dihitung kalau ada breakout. Kalau tidak ada, score = 0.
    if price_breakout != 0.0:
        volume_score = min(max(volume_zscore / 3.0, 0.0), 1.0)  # 0–1
        quality_score = ((volume_score * 0.5) + (body_ratio * 0.5)) * 100
    else:
        quality_score = 0.0

    return {
        "price_breakout": price_breakout,
        "volume_zscore": volume_zscore,
        "body_ratio": body_ratio,
        "quality_score": quality_score,
    }