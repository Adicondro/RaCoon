"""
Relative Strength indicator.

Mengukur seberapa kuat pergerakan sebuah asset dibanding benchmark.
Berguna untuk menjawab: apakah asset ini leading atau lagging?
"""

import pandas as pd


def compute_relative_strength(
    asset_df: pd.DataFrame,
    benchmark_df: pd.DataFrame,
    window: int = 20,
) -> float:
    """
    Hitung Relative Strength asset terhadap benchmark.

    Formula:
        rs = return_asset(window) - return_benchmark(window)

    Positif = asset lebih kuat dari benchmark (leading).
    Negatif = asset lebih lemah dari benchmark (lagging).

    Args:
        asset_df: DataFrame asset dengan kolom 'close'.
        benchmark_df: DataFrame benchmark (e.g., BTCUSDT) dengan kolom 'close'.
        window: jumlah candle untuk menghitung return.

    Returns:
        Relative strength sebagai float (dalam persen).

    Raises:
        ValueError: jika data tidak cukup.
    """
    if len(asset_df) < window + 1:
        raise ValueError(
            f"Asset needs at least {window + 1} candles, got {len(asset_df)}"
        )
    if len(benchmark_df) < window + 1:
        raise ValueError(
            f"Benchmark needs at least {window + 1} candles, "
            f"got {len(benchmark_df)}"
        )

    asset_return = _period_return(asset_df["close"], window)
    benchmark_return = _period_return(benchmark_df["close"], window)

    return float(asset_return - benchmark_return)


def _period_return(series: pd.Series, window: int) -> float:
    """Return persentase perubahan harga selama N candle terakhir."""
    current = series.iloc[-1]
    past = series.iloc[-(window + 1)]
    if past == 0:
        return 0.0
    return float((current - past) / past * 100)