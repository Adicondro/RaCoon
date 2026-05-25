"""Tests untuk volatility indicators."""

import pandas as pd
import numpy as np
import pytest

from app.services.indicators.volatility import (
    compute_atr,
    compute_atr_ratio,
    compute_realized_volatility,
)


def _make_ohlcv(n: int = 100, base_price: float = 100.0) -> pd.DataFrame:
    """Helper: buat OHLCV DataFrame dengan random walk."""
    np.random.seed(42)
    closes = base_price + np.cumsum(np.random.randn(n) * 0.5)
    return pd.DataFrame({
        "open": closes * 0.999,
        "high": closes * 1.005,
        "low": closes * 0.995,
        "close": closes,
        "volume": np.random.uniform(1000, 5000, n),
    })


def test_atr_returns_series():
    df = _make_ohlcv(50)
    atr = compute_atr(df, period=14)
    assert isinstance(atr, pd.Series)
    assert len(atr) == len(df)
    # Baris awal NaN karena belum cukup data untuk rolling
    assert atr.iloc[:13].isna().all()
    assert atr.iloc[14] > 0


def test_atr_ratio_expanding():
    """ATR ratio > 1 kalau candle terakhir lebih volatile."""
    df = _make_ohlcv(100)
    # Paksa candle terakhir jadi sangat volatile
    df.loc[df.index[-1], "high"] = df["close"].iloc[-1] * 1.10
    df.loc[df.index[-1], "low"] = df["close"].iloc[-1] * 0.90
    ratio = compute_atr_ratio(df, period=14, window=50)
    assert ratio > 1.0


def test_realized_volatility_positive():
    df = _make_ohlcv(50)
    rv = compute_realized_volatility(df, window=20)
    assert rv > 0.0


def test_realized_volatility_insufficient_data():
    df = _make_ohlcv(10)
    with pytest.raises(ValueError):
        compute_realized_volatility(df, window=20)