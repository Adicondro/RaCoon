"""
Forex Market Data Service — Base dan Mock Implementation.

Arsitektur:
    BaseForexService (abstract)
        ├── MockForexService     ← dipakai sekarang, 0 cost, data simulasi
        └── FreeForexService     ← slot untuk free tier API nanti
                                   (e.g., frankfurter.app, exchangerate-api)

Mock provider menggenerate data yang realistis secara statistik
sehingga seluruh pipeline (indicators, engines, scoring) bisa jalan
tanpa koneksi ke API manapun.
"""

import random
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone

import numpy as np

from app.core.logger import logger
from app.services.market_data.base_market_data_service import (
    OHLCV,
    BaseMarketDataService,
)

# Harga referensi realistis per symbol (update manual kalau perlu)
_MOCK_BASE_PRICES: dict[str, float] = {
    "XAUUSD": 2350.0,
    "EURUSD": 1.0850,
    "GBPUSD": 1.2700,
    "USDJPY": 154.50,
    "USDCHF": 0.9050,
    "AUDUSD": 0.6550,
    "DXY":    104.50,
}

# Volatility harian per symbol (sebagai persen dari harga)
_MOCK_VOLATILITY: dict[str, float] = {
    "XAUUSD": 0.008,   # 0.8% per candle
    "EURUSD": 0.003,
    "GBPUSD": 0.004,
    "USDJPY": 0.003,
    "USDCHF": 0.003,
    "AUDUSD": 0.004,
    "DXY":    0.002,
}


class BaseForexService(BaseMarketDataService, ABC):
    """Abstract base untuk semua forex data provider."""

    SUPPORTED_SYMBOLS = list(_MOCK_BASE_PRICES.keys())

    @abstractmethod
    async def fetch_candles(
        self, symbol: str, timeframe: str, limit: int = 100
    ) -> list[OHLCV]:
        pass

    @abstractmethod
    async def get_available_symbols(self) -> list[str]:
        pass


class MockForexService(BaseForexService):
    """
    Mock forex provider — generate data simulasi yang realistis secara statistik.

    Dipakai untuk:
    - Local development tanpa API key
    - Unit testing
    - Demo environment

    Data yang digenerate:
    - Random walk berbasis harga referensi
    - Volatility sesuai karakteristik masing-masing pair
    - Volume simulasi (forex tidak punya volume nyata, pakai tick proxy)
    - Seed deterministik per symbol agar reproducible dalam satu session
    """

    # Interval dalam menit per timeframe string
    _TIMEFRAME_MINUTES: dict[str, int] = {
        "1m": 1,
        "5m": 5,
        "15m": 15,
        "1h": 60,
        "4h": 240,
        "1d": 1440,
    }

    async def fetch_candles(
        self, symbol: str, timeframe: str, limit: int = 100
    ) -> list[OHLCV]:
        """
        Generate simulasi OHLCV candles untuk forex symbol.

        Data digenerate dengan random walk dari harga referensi,
        sehingga indicators seperti ATR, volume zscore, dan
        realized volatility bisa dihitung dengan benar.

        Args:
            symbol: e.g., "EURUSD", "XAUUSD"
            timeframe: e.g., "1h", "4h"
            limit: jumlah candle yang digenerate

        Returns:
            List OHLCV dari oldest ke newest.

        Raises:
            ValueError: jika symbol tidak dikenali.
        """
        symbol = symbol.upper()
        if symbol not in _MOCK_BASE_PRICES:
            raise ValueError(
                f"Symbol '{symbol}' tidak dikenali oleh MockForexService. "
                f"Tersedia: {self.SUPPORTED_SYMBOLS}"
            )

        if timeframe not in self._TIMEFRAME_MINUTES:
            raise ValueError(f"Unsupported timeframe: {timeframe}")

        logger.debug(f"[MockForex] Generating {limit} candles for {symbol} {timeframe}")

        base_price = _MOCK_BASE_PRICES[symbol]
        volatility = _MOCK_VOLATILITY.get(symbol, 0.003)
        interval_minutes = self._TIMEFRAME_MINUTES[timeframe]

        # Seed deterministik per symbol agar konsisten dalam satu session
        # Tapi bervariasi per jam agar data "bergerak" dari waktu ke waktu
        hour_seed = datetime.now(timezone.utc).hour
        seed = hash(symbol) % 10000 + hour_seed
        rng = np.random.default_rng(seed)

        candles: list[OHLCV] = []
        current_price = base_price
        now = datetime.now(timezone.utc)

        # Generate dari oldest ke newest
        start_time = now - timedelta(minutes=interval_minutes * limit)

        for i in range(limit):
            ts = start_time + timedelta(minutes=interval_minutes * i)
            timestamp_ms = int(ts.timestamp() * 1000)

            # Random walk
            pct_change = rng.normal(0, volatility)
            open_price = current_price
            close_price = current_price * (1 + pct_change)

            # High/Low realistis
            intra_range = abs(rng.normal(0, volatility * 0.5))
            high_price = max(open_price, close_price) * (1 + intra_range)
            low_price = min(open_price, close_price) * (1 - intra_range)

            # Volume simulasi (proxy tick volume)
            base_volume = 1000.0
            volume = float(rng.uniform(base_volume * 0.5, base_volume * 2.0))

            # Sesekali spike volume untuk anomaly detection bisa kerja
            if rng.random() < 0.05:  # 5% chance spike
                volume *= rng.uniform(2.5, 5.0)

            candles.append(OHLCV(
                timestamp=timestamp_ms,
                open=round(open_price, 5),
                high=round(high_price, 5),
                low=round(low_price, 5),
                close=round(close_price, 5),
                volume=round(volume, 2),
            ))

            current_price = close_price

        return candles

    async def get_available_symbols(self) -> list[str]:
        """Return semua forex symbols yang tersedia di mock provider."""
        return self.SUPPORTED_SYMBOLS

    async def close(self) -> None:
        """No-op — mock tidak punya HTTP client."""
        pass