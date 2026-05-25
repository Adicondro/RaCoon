"""Tests untuk volume indicators."""

import pandas as pd
import numpy as np
import pytest

from app.services.indicators.volume import compute_volume_zscore, compute_volume_ratio


def _make_df(volumes: list[float]) -> pd.DataFrame:
    """Helper: buat DataFrame minimal untuk testing."""
    n = len(volumes)
    return pd.DataFrame({
        "open": [1.0] * n,
        "high": [1.1] * n,
        "low": [0.9] * n,
        "close": [1.0] * n,
        "volume": volumes,
    })


def test_volume_zscore_normal():
    """Volume sama dengan rata-rata harus return zscore mendekati 0."""
    volumes = [100.0] * 21  # 20 baseline + 1 current, semua sama
    df = _make_df(volumes)
    zscore = compute_volume_zscore(df, window=20)
    assert abs(zscore) < 0.01


def test_volume_zscore_spike():
    """Volume spike harus return zscore positif tinggi."""
    # Baseline dengan sedikit variasi (realistis), lalu spike besar
    np.random.seed(42)
    baseline = list(100.0 + np.random.randn(20) * 5)  # mean ~100, std ~5
    volumes = baseline + [500.0]  # 500 jauh di atas baseline
    df = _make_df(volumes)
    zscore = compute_volume_zscore(df, window=20)
    assert zscore > 2.0


def test_volume_zscore_insufficient_data():
    """Kurang data harus raise ValueError."""
    df = _make_df([100.0] * 5)
    with pytest.raises(ValueError):
        compute_volume_zscore(df, window=20)


def test_volume_ratio():
    """Volume 2x rata-rata harus return ratio 2.0."""
    volumes = [100.0] * 20 + [200.0]
    df = _make_df(volumes)
    ratio = compute_volume_ratio(df, window=20)
    assert abs(ratio - 2.0) < 0.01