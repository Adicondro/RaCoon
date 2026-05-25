"""
Test Binance market data service.
Run: pytest tests/test_binance_service.py -v
"""

import pytest
from app.services.market_data.binance_service import BinanceMarketDataService


@pytest.mark.asyncio
async def test_fetch_btc_candles():
    """Test fetching BTC 1h candles from Binance."""
    service = BinanceMarketDataService()
    try:
        candles = await service.fetch_candles("BTCUSDT", "1h", limit=10)
        assert len(candles) == 10
        assert candles[0].timestamp < candles[-1].timestamp  # oldest first
        assert all(c.close > 0 for c in candles)
        print(f"✓ Fetched {len(candles)} BTC candles")
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_dataframe_conversion():
    """Test OHLCV to DataFrame conversion."""
    service = BinanceMarketDataService()
    try:
        candles = await service.fetch_candles("ETHUSDT", "1h", limit=5)
        df = service.ohlcv_to_dataframe(candles)
        
        assert len(df) == 5
        assert list(df.columns) == ["open", "high", "low", "close", "volume"]
        assert df.index.name == "datetime"
        print(f"✓ DataFrame conversion works, shape: {df.shape}")
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_invalid_timeframe():
    """Test error handling untuk timeframe invalid."""
    service = BinanceMarketDataService()
    try:
        with pytest.raises(ValueError, match="Unsupported timeframe"):
            await service.fetch_candles("BTCUSDT", "999m", limit=10)
        print("✓ Invalid timeframe raises ValueError")
    finally:
        await service.close()