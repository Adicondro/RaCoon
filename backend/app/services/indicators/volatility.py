"""
Volatility indicators.

Dua pendekatan:
1. ATR Ratio — volatility relatif terhadap historisnya.
2. Realized Volatility — annualized std of log returns.
"""

import numpy as np
import pandas as pd


def compute_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Hitung Average True Range (ATR).

    True Range = max(high - low, |high - prev_close|, |low - prev_close|)
    ATR = rolling mean of True Range.

    Args:
        df: DataFrame dengan kolom 'high', 'low', 'close'.
        period: rolling window untuk ATR (default 14).

    Returns:
        pandas Series berisi nilai ATR, index sama dengan df.
    """
    high = df["high"]
    low = df["low"]
    close = df["close"]
    prev_close = close.shift(1)

    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    return tr.rolling(window=period).mean()


def compute_atr_ratio(df: pd.DataFrame, period: int = 14, window: int = 50) -> float:
    """
    Rasio ATR terkini terhadap ATR rata-rata historisnya.

    Formula:
        atr_ratio = current_atr / mean(atr[-window:])

    Returns:
        Float. > 1.0 artinya volatility sedang expanding.
        < 1.0 artinya sedang compressing.

    Raises:
        ValueError: jika data tidak cukup.
    """
    min_required = period + window
    if len(df) < min_required:
        raise ValueError(
            f"Need at least {min_required} candles, got {len(df)}"
        )

    atr_series = compute_atr(df, period=period).dropna()
    current_atr = atr_series.iloc[-1]
    historical_mean = atr_series.iloc[-window:].mean()

    if historical_mean == 0:
        return 1.0

    return float(current_atr / historical_mean)


def compute_realized_volatility(
    df: pd.DataFrame, window: int = 20, annualize: bool = True
) -> float:
    """
    Hitung Realized Volatility dari log returns.

    Formula:
        rv = std(log(close_t / close_t-1)) * sqrt(periods_per_year)

    Args:
        df: DataFrame dengan kolom 'close'.
        window: jumlah candle untuk menghitung std.
        annualize: kalau True, kalikan dengan sqrt(252) untuk daily,
                   atau disesuaikan. Default True.

    Returns:
        Realized volatility sebagai float (persentase tahunan jika annualized).
    """
    if len(df) < window + 1:
        raise ValueError(
            f"Need at least {window + 1} candles, got {len(df)}"
        )

    log_returns = np.log(df["close"] / df["close"].shift(1)).dropna()
    rv = log_returns.iloc[-window:].std()

    if annualize:
        rv = rv * np.sqrt(252)

    return float(rv)