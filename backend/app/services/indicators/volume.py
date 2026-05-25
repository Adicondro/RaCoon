"""
Volume indicators.

Mendeteksi apakah volume saat ini abnormal dibanding historisnya.
Metode utama: Z-Score — seberapa jauh nilai sekarang dari rata-rata,
diukur dalam satuan standar deviasi.
"""

import numpy as np
import pandas as pd


def compute_volume_zscore(df: pd.DataFrame, window: int = 20) -> float:
    """
    Hitung Z-Score volume candle terakhir terhadap window candle sebelumnya.

    Formula:
        z = (current_volume - mean(window)) / std(window)

    Args:
        df: DataFrame dengan kolom 'volume', index datetime, oldest first.
        window: jumlah candle historis sebagai baseline (default 20).

    Returns:
        Z-Score sebagai float. Positif = volume di atas rata-rata.
        Nilai > 2.0 dianggap elevated, > 3.0 dianggap extreme.

    Raises:
        ValueError: jika data kurang dari window + 1.
    """
    if len(df) < window + 1:
        raise ValueError(
            f"Need at least {window + 1} candles, got {len(df)}"
        )

    series = df["volume"]
    baseline = series.iloc[-(window + 1):-1]
    current = series.iloc[-1]

    mean = baseline.mean()
    std = baseline.std()

    if std == 0:
        return 0.0

    return float((current - mean) / std)


def compute_volume_ratio(df: pd.DataFrame, window: int = 20) -> float:
    """
    Rasio volume candle terakhir terhadap rata-rata window.

    Formula:
        ratio = current_volume / mean(window)

    Returns:
        Float > 1.0 artinya volume di atas rata-rata.
        Contoh: 2.5 artinya volume 2.5x rata-rata normal.
    """
    if len(df) < window + 1:
        raise ValueError(
            f"Need at least {window + 1} candles, got {len(df)}"
        )

    series = df["volume"]
    baseline = series.iloc[-(window + 1):-1]
    current = series.iloc[-1]

    mean = baseline.mean()
    if mean == 0:
        return 1.0

    return float(current / mean)