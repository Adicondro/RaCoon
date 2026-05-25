"""
Abstract base untuk semua market data provider.
Setiap exchange (Binance, Forex, dll) inherit dari sini.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


@dataclass
class OHLCV:
    """Single candlestick."""
    timestamp: int          # unix ms
    open: float
    high: float
    low: float
    close: float
    volume: float


class BaseMarketDataService(ABC):
    """Abstract interface untuk fetch market data."""

    @abstractmethod
    async def fetch_candles(
        self, symbol: str, timeframe: str, limit: int = 100
    ) -> list[OHLCV]:
        """
        Fetch recent OHLCV candles.
        
        Args:
            symbol: e.g., "BTCUSDT"
            timeframe: e.g., "1h", "4h", "1d"
            limit: how many candles to fetch (default 100)
        
        Returns:
            List of OHLCV candles, oldest first.
        
        Raises:
            Exception if API call fails.
        """
        pass

    @abstractmethod
    async def get_available_symbols(self) -> list[str]:
        """Return list of tradeable symbols for this provider."""
        pass

    def ohlcv_to_dataframe(self, candles: list[OHLCV]) -> pd.DataFrame:
        """Convert list of OHLCV to pandas DataFrame."""
        data = {
            "timestamp": [c.timestamp for c in candles],
            "open": [c.open for c in candles],
            "high": [c.high for c in candles],
            "low": [c.low for c in candles],
            "close": [c.close for c in candles],
            "volume": [c.volume for c in candles],
        }
        df = pd.DataFrame(data)
        df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
        df = df.set_index("datetime")
        return df[["open", "high", "low", "close", "volume"]]