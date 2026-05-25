"""
Tests untuk breakout quality indicator.
"""

import numpy as np
import pandas as pd
import pytest

from app.services.indicators.breakout import compute_breakout_quality


def _make_ohlcv(n: int = 50, base: float = 100.0) -> pd.DataFrame:
    """Helper: buat OHLCV DataFrame dengan random walk kecil."""
    np.random.seed(99)
    closes = base + np.cumsum(np.random.randn(n) * 0.3)
    return pd.DataFrame({
        "open": closes * 0.999,
        "high": closes * 1.002,
        "low": closes * 0.998,
        "close": closes,
        "volume": np.random.uniform(1000, 3000, n),
    })


def test_breakout_quality_returns_dict():
    """Fungsi harus return dict dengan keys yang benar."""
    df = _make_ohlcv(60)
    result = compute_breakout_quality(df, lookback=20, volume_window=20)
    assert isinstance(result, dict)
    assert "price_breakout" in result
    assert "volume_zscore" in result
    assert "body_ratio" in result
    assert "quality_score" in result


def test_no_breakout_score_is_zero():
    """
    Kalau harga tidak breakout dari range, quality_score harus 0.
    Buat data yang flat — tidak ada breakout.
    """
    closes = [100.0] * 50
    df = pd.DataFrame({
        "open": [99.9] * 50,
        "high": [100.5] * 50,
        "low": [99.5] * 50,
        "close": closes,
        "volume": [1000.0] * 50,
    })
    result = compute_breakout_quality(df, lookback=20, volume_window=20)
    assert result["price_breakout"] == 0.0
    assert result["quality_score"] == 0.0


def test_upside_breakout_detected():
    """
    Candle terakhir close jauh di atas range — harus terdeteksi breakout up.
    """
    np.random.seed(42)
    # 40 candle ranging di sekitar 100
    base_closes = list(100.0 + np.random.randn(40) * 0.2)
    # Candle terakhir breakout kuat ke atas
    base_closes.append(115.0)

    df = pd.DataFrame({
        "open": [c * 0.999 for c in base_closes],
        "high": [c * 1.003 for c in base_closes],
        "low": [c * 0.997 for c in base_closes],
        "close": base_closes,
        "volume": [1000.0] * 40 + [5000.0],  # volume spike saat breakout
    })

    result = compute_breakout_quality(df, lookback=20, volume_window=20)
    assert result["price_breakout"] == 1.0


def test_downside_breakdown_detected():
    """
    Candle terakhir close jauh di bawah range — harus terdeteksi breakdown.
    """
    np.random.seed(42)
    base_closes = list(100.0 + np.random.randn(40) * 0.2)
    base_closes.append(85.0)  # breakdown

    df = pd.DataFrame({
        "open": [c * 1.001 for c in base_closes],
        "high": [c * 1.003 for c in base_closes],
        "low": [c * 0.997 for c in base_closes],
        "close": base_closes,
        "volume": [1000.0] * 40 + [5000.0],
    })

    result = compute_breakout_quality(df, lookback=20, volume_window=20)
    assert result["price_breakout"] == -1.0


def test_body_ratio_between_0_and_1():
    """Body ratio harus selalu antara 0 dan 1."""
    df = _make_ohlcv(60)
    result = compute_breakout_quality(df)
    assert 0.0 <= result["body_ratio"] <= 1.0


def test_insufficient_data_raises():
    """Kurang data harus raise ValueError."""
    df = _make_ohlcv(10)
    with pytest.raises(ValueError):
        compute_breakout_quality(df, lookback=20, volume_window=20)