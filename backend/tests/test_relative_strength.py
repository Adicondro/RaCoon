"""
Tests untuk relative strength indicator.
"""

import numpy as np
import pandas as pd
import pytest

from app.services.indicators.relative_strength import compute_relative_strength


def _make_df(closes: list[float]) -> pd.DataFrame:
    n = len(closes)
    return pd.DataFrame({
        "open": [c * 0.999 for c in closes],
        "high": [c * 1.002 for c in closes],
        "low": [c * 0.998 for c in closes],
        "close": closes,
        "volume": [1000.0] * n,
    })


def test_rs_positive_when_asset_outperforms():
    """
    Asset naik lebih kencang dari benchmark harus return RS positif.
    """
    # Gunakan gradual climb agar window calculation benar
    benchmark_closes = [100.0 + i * 0.2 for i in range(21)]  # naik pelan
    asset_closes     = [100.0 + i * 0.8 for i in range(21)]  # naik lebih cepat

    asset_df     = _make_df(asset_closes)
    benchmark_df = _make_df(benchmark_closes)

    rs = compute_relative_strength(asset_df, benchmark_df, window=10)
    assert rs > 0.0


def test_rs_negative_when_asset_underperforms():
    """
    Asset naik lebih lambat dari benchmark harus return RS negatif.
    """
    benchmark_closes = [100.0 + i * 0.8 for i in range(21)]  # naik cepat
    asset_closes     = [100.0 + i * 0.1 for i in range(21)]  # naik lambat

    asset_df     = _make_df(asset_closes)
    benchmark_df = _make_df(benchmark_closes)

    rs = compute_relative_strength(asset_df, benchmark_df, window=10)
    assert rs < 0.0


def test_rs_zero_when_identical():
    """
    Asset dan benchmark identik harus return RS mendekati 0.
    """
    closes = [100.0] * 10 + [105.0] * 11
    asset_df = _make_df(closes)
    benchmark_df = _make_df(closes)

    rs = compute_relative_strength(asset_df, benchmark_df, window=10)
    assert abs(rs) < 0.01


def test_rs_insufficient_data_raises():
    """Kurang data harus raise ValueError."""
    asset_df = _make_df([100.0] * 5)
    benchmark_df = _make_df([100.0] * 5)

    with pytest.raises(ValueError):
        compute_relative_strength(asset_df, benchmark_df, window=20)