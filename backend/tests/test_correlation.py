"""
Tests untuk correlation indicators.
"""

import numpy as np
import pandas as pd
import pytest

from app.services.indicators.correlation import (
    compute_rolling_correlation,
    compute_correlation_shift,
)


def _make_df(closes: list[float]) -> pd.DataFrame:
    n = len(closes)
    return pd.DataFrame({
        "open": [c * 0.999 for c in closes],
        "high": [c * 1.002 for c in closes],
        "low": [c * 0.998 for c in closes],
        "close": closes,
        "volume": [1000.0] * n,
    })


def test_correlation_identical_series_is_one():
    """Dua series identik harus return korelasi 1.0."""
    np.random.seed(1)
    closes = list(100 + np.cumsum(np.random.randn(50)))
    df_a = _make_df(closes)
    df_b = _make_df(closes)

    corr = compute_rolling_correlation(df_a, df_b, window=20)
    assert abs(corr - 1.0) < 0.001


def test_correlation_inverse_series_is_negative():
    """Series yang berlawanan harus return korelasi negatif."""
    np.random.seed(2)
    returns = np.random.randn(50) * 0.5
    closes_a = list(100 + np.cumsum(returns))
    closes_b = list(100 + np.cumsum(-returns))  # inverse

    df_a = _make_df(closes_a)
    df_b = _make_df(closes_b)

    corr = compute_rolling_correlation(df_a, df_b, window=20)
    assert corr < -0.9


def test_correlation_bounded():
    """Korelasi harus selalu antara -1 dan 1."""
    np.random.seed(3)
    closes_a = list(100 + np.cumsum(np.random.randn(50)))
    closes_b = list(100 + np.cumsum(np.random.randn(50)))

    df_a = _make_df(closes_a)
    df_b = _make_df(closes_b)

    corr = compute_rolling_correlation(df_a, df_b, window=20)
    assert -1.0 <= corr <= 1.0


def test_correlation_shift_returns_float():
    """Correlation shift harus return float."""
    np.random.seed(4)
    closes_a = list(100 + np.cumsum(np.random.randn(60)))
    closes_b = list(100 + np.cumsum(np.random.randn(60)))

    df_a = _make_df(closes_a)
    df_b = _make_df(closes_b)

    shift = compute_correlation_shift(df_a, df_b, short_window=10, long_window=30)
    assert isinstance(shift, float)
    assert -2.0 <= shift <= 2.0


def test_correlation_insufficient_data_raises():
    """Kurang data harus raise ValueError."""
    df_a = _make_df([100.0] * 5)
    df_b = _make_df([100.0] * 5)

    with pytest.raises(ValueError):
        compute_rolling_correlation(df_a, df_b, window=20)