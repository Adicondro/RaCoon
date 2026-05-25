"""
Regime Engine.

Mengklasifikasi kondisi market secara keseluruhan berdasarkan
agregasi sinyal dari semua asset dalam satu workspace.

Pertanyaan yang dijawab:
- Apakah market sedang trending, ranging, compressing, atau volatile?
- Seberapa kuat breadth (partisipasi asset)?
- Seberapa reliable breakout di kondisi ini?

Input : list[AnomalyResult] — satu per asset dalam workspace.
Output: RegimeResult — label + notes siap kirim ke frontend.

Tidak ada HTTP, tidak ada DB di sini.
Semua fungsi pure dan testable.
"""

from dataclasses import dataclass, field

from app.core.constants import (
    AnomalyLabel,
    BreakoutReliability,
    BreadthState,
    MarketRegime,
    RelativeStrengthLabel,
    VolatilityState,
)
from app.services.engines.anomaly_engine import AnomalyResult


@dataclass
class RegimeResult:
    """
    Hasil klasifikasi regime untuk satu workspace.
    Satu RegimeResult merepresentasikan kondisi market secara keseluruhan,
    bukan kondisi individual asset.
    """
    regime: MarketRegime
    volatility_state: VolatilityState
    breadth_state: BreadthState
    breakout_reliability: BreakoutReliability
    notes: list[str] = field(default_factory=list)


# ── Sub-classifiers ───────────────────────────────────────────────────────────

def classify_market_breadth(results: list[AnomalyResult]) -> BreadthState:
    """
    Klasifikasi breadth — seberapa banyak asset yang berpartisipasi
    dalam pergerakan (strong relative strength).

    Formula:
        strong_ratio = jumlah asset dengan RS STRONG / total asset

        > 0.6  → STRONG  (mayoritas asset leading)
        0.3–0.6 → MIXED
        < 0.3  → WEAK   (mayoritas asset lagging atau neutral)

    Args:
        results: list AnomalyResult dari semua asset di workspace.

    Returns:
        BreadthState enum.
    """
    if not results:
        return BreadthState.WEAK

    strong_count = sum(
        1 for r in results
        if r.relative_strength == RelativeStrengthLabel.STRONG
    )
    strong_ratio = strong_count / len(results)

    if strong_ratio > 0.6:
        return BreadthState.STRONG
    elif strong_ratio >= 0.3:
        return BreadthState.MIXED
    return BreadthState.WEAK


def classify_aggregate_volatility(results: list[AnomalyResult]) -> VolatilityState:
    """
    Klasifikasi volatility state secara agregat dari semua asset.

    Logika: ambil volatility state yang paling dominan.
    Kalau ada tie, prioritaskan yang lebih ekstrem
    (ELEVATED > EXPANDING > COMPRESSING > NORMAL).

    Args:
        results: list AnomalyResult dari semua asset di workspace.

    Returns:
        VolatilityState enum yang paling representatif.
    """
    if not results:
        return VolatilityState.NORMAL

    priority = {
        VolatilityState.ELEVATED: 4,
        VolatilityState.EXPANDING: 3,
        VolatilityState.COMPRESSING: 2,
        VolatilityState.NORMAL: 1,
    }

    # Hitung frekuensi setiap state
    counts: dict[VolatilityState, int] = {}
    for r in results:
        counts[r.volatility_state] = counts.get(r.volatility_state, 0) + 1

    # Kalau ada satu asset ELEVATED, aggregate langsung ELEVATED
    # karena satu asset yang sangat volatile cukup untuk mempengaruhi regime
    if counts.get(VolatilityState.ELEVATED, 0) >= 1:
        return VolatilityState.ELEVATED

    # Ambil yang paling dominan, tie-break dengan priority
    dominant = max(counts.items(), key=lambda x: (x[1], priority[x[0]]))
    return dominant[0]


def classify_breakout_reliability(
    regime: MarketRegime,
    volatility_state: VolatilityState,
    breadth_state: BreadthState,
) -> BreakoutReliability:
    """
    Klasifikasi seberapa reliable breakout di kondisi regime ini.

    Logika discretionary trader:
    - TREND_EXPANSION + STRONG breadth = breakout paling reliable
    - VOLATILE = breakout sering fakeout, reliability LOW
    - COMPRESSION = breakout belum terkonfirmasi, MEDIUM
    - RANGING = breakout sering reversal, LOW-MEDIUM

    Args:
        regime: hasil klasifikasi regime.
        volatility_state: hasil klasifikasi volatility agregat.
        breadth_state: hasil klasifikasi breadth.

    Returns:
        BreakoutReliability enum.
    """
    if regime == MarketRegime.TREND_EXPANSION and breadth_state == BreadthState.STRONG:
        return BreakoutReliability.HIGH

    if regime == MarketRegime.VOLATILE:
        return BreakoutReliability.LOW

    if regime == MarketRegime.COMPRESSION:
        return BreakoutReliability.MEDIUM

    if regime == MarketRegime.RANGING:
        if breadth_state == BreadthState.STRONG:
            return BreakoutReliability.MEDIUM
        return BreakoutReliability.LOW

    # TREND_EXPANSION tapi breadth tidak strong
    if regime == MarketRegime.TREND_EXPANSION:
        return BreakoutReliability.MEDIUM

    return BreakoutReliability.LOW


def classify_regime(
    results: list[AnomalyResult],
    volatility_state: VolatilityState,
    breadth_state: BreadthState,
) -> MarketRegime:
    """
    Klasifikasi market regime dari agregasi sinyal workspace.

    Decision tree:
    1. Kalau volatility ELEVATED dan breadth WEAK  → VOLATILE
       (market chaotic, tidak ada arah yang jelas)
    2. Kalau volatility ELEVATED/EXPANDING dan breadth STRONG → TREND_EXPANSION
       (market bergerak kuat dengan partisipasi luas)
    3. Kalau volatility COMPRESSING di mayoritas asset → COMPRESSION
       (market sedang coiling, menunggu katalis)
    4. Default → RANGING
       (tidak ada kondisi ekstrem yang terdeteksi)

    Args:
        results: list AnomalyResult dari semua asset.
        volatility_state: aggregate volatility state.
        breadth_state: aggregate breadth state.

    Returns:
        MarketRegime enum.
    """
    if not results:
        return MarketRegime.RANGING

    # ── Rule 1: Volatile — chaos ──────────────────────────────────────────────
    if (
        volatility_state == VolatilityState.ELEVATED
        and breadth_state == BreadthState.WEAK
    ):
        return MarketRegime.VOLATILE

    # ── Rule 2: Trend Expansion ───────────────────────────────────────────────
    if volatility_state in (VolatilityState.ELEVATED, VolatilityState.EXPANDING):
        if breadth_state in (BreadthState.STRONG, BreadthState.MIXED):
            return MarketRegime.TREND_EXPANSION

    # ── Rule 3: Compression ───────────────────────────────────────────────────
    compressing_count = sum(
        1 for r in results
        if r.volatility_state == VolatilityState.COMPRESSING
    )
    if compressing_count / len(results) >= 0.5:
        return MarketRegime.COMPRESSION

    # ── Rule 4: Default → Ranging ─────────────────────────────────────────────
    return MarketRegime.RANGING


def build_regime_notes(
    results: list[AnomalyResult],
    regime: MarketRegime,
    volatility_state: VolatilityState,
    breadth_state: BreadthState,
    breakout_reliability: BreakoutReliability,
) -> list[str]:
    """
    Generate human-readable notes tentang kondisi regime saat ini.
    Dipakai oleh discretionary trader sebagai context cepat.

    Returns:
        List of strings, masing-masing satu observasi.
    """
    notes = []
    symbols = [r.symbol for r in results]
    symbols_str = ", ".join(symbols) if symbols else "assets"

    # ── Regime notes ──────────────────────────────────────────────────────────
    if regime == MarketRegime.TREND_EXPANSION:
        notes.append(
            f"{symbols_str} bergerak directional dengan volatility {volatility_state.value.lower()}"
        )
    elif regime == MarketRegime.VOLATILE:
        notes.append(
            f"Market chaotic — volatility elevated tapi tidak ada arah breadth yang jelas"
        )
    elif regime == MarketRegime.COMPRESSION:
        notes.append(
            f"Mayoritas asset sedang compressing — kemungkinan breakout incoming"
        )
    elif regime == MarketRegime.RANGING:
        notes.append(
            f"Market ranging — tidak ada sinyal directional yang kuat"
        )

    # ── Breakout reliability notes ────────────────────────────────────────────
    if breakout_reliability == BreakoutReliability.HIGH:
        notes.append("Kondisi mendukung breakout trading — reliability tinggi")
    elif breakout_reliability == BreakoutReliability.LOW:
        notes.append("Breakout berisiko fakeout di kondisi ini — hati-hati")
    elif breakout_reliability == BreakoutReliability.MEDIUM:
        notes.append("Breakout perlu konfirmasi tambahan sebelum entry")

    # ── Sizing notes ──────────────────────────────────────────────────────────
    if volatility_state == VolatilityState.ELEVATED:
        notes.append("Volatility sangat tinggi — pertimbangkan sizing lebih kecil")
    elif volatility_state == VolatilityState.COMPRESSING:
        notes.append("Volatility rendah — sizing normal, tunggu konfirmasi arah")

    # ── Volume anomaly notes ───────────────────────────────────────────────────
    extreme_volume = [
        r.symbol for r in results
        if r.volume_anomaly == AnomalyLabel.EXTREME
    ]
    if extreme_volume:
        notes.append(
            f"Volume extreme terdeteksi pada: {', '.join(extreme_volume)}"
        )

    return notes


def run_regime_engine(results: list[AnomalyResult]) -> RegimeResult:
    """
    Entry point utama regime engine.

    Terima list AnomalyResult dari semua asset di workspace,
    klasifikasikan regime secara keseluruhan, return RegimeResult.

    Args:
        results: list AnomalyResult, satu per asset.
                 Minimal 1 asset, tidak ada batas maksimum.

    Returns:
        RegimeResult lengkap siap dikirim ke API layer.

    Raises:
        ValueError: jika results kosong.
    """
    if not results:
        raise ValueError("Regime engine membutuhkan minimal 1 AnomalyResult")

    breadth_state = classify_market_breadth(results)
    volatility_state = classify_aggregate_volatility(results)
    regime = classify_regime(results, volatility_state, breadth_state)
    breakout_reliability = classify_breakout_reliability(
        regime, volatility_state, breadth_state
    )
    notes = build_regime_notes(
        results, regime, volatility_state, breadth_state, breakout_reliability
    )

    return RegimeResult(
        regime=regime,
        volatility_state=volatility_state,
        breadth_state=breadth_state,
        breakout_reliability=breakout_reliability,
        notes=notes,
    )