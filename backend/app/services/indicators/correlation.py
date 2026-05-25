"""
Rolling Correlation indicator.

Mengukur apakah hubungan antar asset berubah — correlation shift
bisa jadi sinyal early warning bahwa market structure sedang berubah.
"""

import pandas as pd


def compute_rolling_correlation(
    asset_df: pd.DataFrame,
    benchmark_df: pd.DataFrame,
    window: int = 20,
) -> float:
    """
    Hitung rolling correlation returns asset vs benchmark pada window terakhir.

    Args:
        asset_df: DataFrame dengan kolom 'close'.
        benchmark_df: DataFrame dengan kolom 'close'.
        window: rolling window untuk correlation.

    Returns:
        Correlation coefficient, -1.0 sampai 1.0.
        1.0 = bergerak identik, -1.0 = bergerak berlawanan, 0.0 = tidak ada hubungan.
    """
    min_required = window + 1
    if len(asset_df) < min_required or len(benchmark_df) < min_required:
        raise ValueError(
            f"Need at least {min_required} candles for both assets"
        )

    asset_returns = asset_df["close"].pct_change().dropna()
    bench_returns = benchmark_df["close"].pct_change().dropna()

    # Ambil window terkini dari masing-masing
    asset_window = asset_returns.iloc[-window:]
    bench_window = bench_returns.iloc[-window:]

    # Align by position (data sudah sorted oldest first)
    min_len = min(len(asset_window), len(bench_window))
    correlation = asset_window.iloc[-min_len:].corr(bench_window.iloc[-min_len:])

    return float(correlation) if not pd.isna(correlation) else 0.0


def compute_correlation_shift(
    asset_df: pd.DataFrame,
    benchmark_df: pd.DataFrame,
    short_window: int = 10,
    long_window: int = 30,
) -> float:
    """
    Hitung perubahan correlation: short window vs long window.

    Formula:
        shift = corr(short_window) - corr(long_window)

    Positif = correlation meningkat baru-baru ini (konvergensi).
    Negatif = correlation menurun (divergensi / decoupling).

    Returns:
        Float antara -2.0 dan 2.0.
    """
    short_corr = compute_rolling_correlation(asset_df, benchmark_df, short_window)
    long_corr = compute_rolling_correlation(asset_df, benchmark_df, long_window)
    return float(short_corr - long_corr)