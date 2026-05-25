"""
Math utilities.
Pure functions — no side effects, no imports dari app layer.
"""

import numpy as np


def safe_zscore(value: float, mean: float, std: float) -> float:
    """
    Hitung Z-Score dengan aman — return 0.0 kalau std terlalu kecil.

    Args:
        value: nilai yang dievaluasi.
        mean: rata-rata baseline.
        std: standar deviasi baseline.

    Returns:
        Z-Score sebagai float.
    """
    if std < 1e-10:
        return 0.0
    return float((value - mean) / std)


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Pastikan value berada dalam range [min_val, max_val]."""
    return max(min_val, min(max_val, value))


def pct_change(current: float, previous: float) -> float:
    """
    Hitung persentase perubahan dari previous ke current.

    Returns:
        Persentase sebagai float. 0.0 kalau previous == 0.
    """
    if previous == 0:
        return 0.0
    return float((current - previous) / previous * 100)