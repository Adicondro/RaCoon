"""
Shared enums and constants used across services, engines, and schemas.
Add new labels here — never inline string literals in business logic.
"""

from enum import Enum


class AssetCategory(str, Enum):
    CRYPTO = "crypto"
    FOREX = "forex"


class Timeframe(str, Enum):
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    FIFTEEN_MINUTES = "15m"
    ONE_HOUR = "1h"
    FOUR_HOURS = "4h"
    ONE_DAY = "1d"


class AnomalyLabel(str, Enum):
    NORMAL = "NORMAL"
    ELEVATED = "ELEVATED"
    HIGH = "HIGH"
    EXTREME = "EXTREME"


class VolatilityState(str, Enum):
    COMPRESSING = "COMPRESSING"
    NORMAL = "NORMAL"
    EXPANDING = "EXPANDING"
    ELEVATED = "ELEVATED"


class RelativeStrengthLabel(str, Enum):
    WEAK = "WEAK"
    NEUTRAL = "NEUTRAL"
    STRONG = "STRONG"


class BreakoutQuality(str, Enum):
    WEAK = "WEAK"
    MEDIUM = "MEDIUM"
    STRONG = "STRONG"


class MarketRegime(str, Enum):
    RANGING = "RANGING"
    TREND_EXPANSION = "TREND_EXPANSION"
    COMPRESSION = "COMPRESSION"
    VOLATILE = "VOLATILE"


class BreadthState(str, Enum):
    WEAK = "WEAK"
    MIXED = "MIXED"
    STRONG = "STRONG"


class BreakoutReliability(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
