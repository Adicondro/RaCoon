"""
Binance public API market data service.
No API key required — public endpoints only.
Rate limit: 1200 requests per minute.
"""

import httpx

from app.core.logger import logger
from app.services.market_data.base_market_data_service import (
    BaseMarketDataService,
    OHLCV,
)


class BinanceMarketDataService(BaseMarketDataService):
    """Fetch OHLCV from Binance public REST API."""

    BASE_URL = "https://api.binance.com/api/v3"
    REQUEST_TIMEOUT = 10

    # Mapping dari RaCoon timeframe ke Binance kline interval
    TIMEFRAME_MAP = {
        "1m": "1m",
        "5m": "5m",
        "15m": "15m",
        "1h": "1h",
        "4h": "4h",
        "1d": "1d",
    }

    def __init__(self) -> None:
        self.client = httpx.AsyncClient(timeout=self.REQUEST_TIMEOUT)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    async def fetch_candles(
        self, symbol: str, timeframe: str, limit: int = 100
    ) -> list[OHLCV]:
        """
        Fetch OHLCV candles from Binance.
        
        Args:
            symbol: e.g., "BTCUSDT"
            timeframe: e.g., "1h"
            limit: number of candles (max 1000)
        
        Returns:
            List of OHLCV, oldest first.
        """
        if limit > 1000:
            limit = 1000

        interval = self.TIMEFRAME_MAP.get(timeframe)
        if not interval:
            raise ValueError(f"Unsupported timeframe: {timeframe}")

        url = f"{self.BASE_URL}/klines"
        params = {
            "symbol": symbol.upper(),
            "interval": interval,
            "limit": limit,
        }

        try:
            logger.debug(f"Fetching {symbol} {timeframe} from Binance…")
            response = await self.client.get(url, params=params)
            response.raise_for_status()
        except httpx.HTTPError as e:
            logger.error(f"Binance API error for {symbol}: {e}")
            raise

        data = response.json()
        candles = []

        for row in data:
            # Binance kline format:
            # [open_time, open, high, low, close, volume, close_time, ...]
            candles.append(
                OHLCV(
                    timestamp=int(row[0]),
                    open=float(row[1]),
                    high=float(row[2]),
                    low=float(row[3]),
                    close=float(row[4]),
                    volume=float(row[7]),  # quote asset volume
                )
            )

        logger.debug(f"Fetched {len(candles)} candles for {symbol}")
        return candles

    async def get_available_symbols(self) -> list[str]:
        """Fetch list of all Binance spot trading pairs."""
        url = f"{self.BASE_URL}/exchangeInfo"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            data = response.json()
            symbols = [s["symbol"] for s in data["symbols"] if s["status"] == "TRADING"]
            return sorted(symbols)
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch Binance symbols: {e}")
            return []

    async def close(self) -> None:
        """Close HTTP client."""
        await self.client.aclose()