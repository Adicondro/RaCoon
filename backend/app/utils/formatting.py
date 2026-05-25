"""
Formatting utilities untuk output yang konsisten.
"""

from datetime import datetime, timezone


def utc_now_iso() -> str:
    """Return current UTC time sebagai ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


def format_score(score: int) -> str:
    """
    Format anomaly score dengan label tier.

    Returns:
        String seperti "87 (EXTREME)" atau "42 (MODERATE)"
    """
    if score >= 81:
        tier = "EXTREME"
    elif score >= 61:
        tier = "ELEVATED"
    elif score >= 31:
        tier = "MODERATE"
    else:
        tier = "NORMAL"
    return f"{score} ({tier})"


def pipe_to_list(raw: str) -> list[str]:
    """Parse pipe-separated string ke list. Kebalikan dari '|'.join(list)."""
    if not raw:
        return []
    return [item.strip() for item in raw.split("|") if item.strip()]