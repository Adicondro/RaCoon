"""
Tests untuk MockForexService.
Tidak membutuhkan koneksi internet — semua data simulasi.
"""

import pytest

from app.services.market_data.forex_service import MockForexService


@pytest.mark.asyncio
async def test_fetch_eurusd_candles():
    """Mock harus generate candles dengan jumlah yang diminta."""
    service = MockForexService()
    candles = await service.fetch_candles("EURUSD", "1h", limit=50)
    assert len(candles) == 50
    assert all(c.close > 0 for c in candles)
    assert candles[0].timestamp < candles[-1].timestamp  # oldest first


@pytest.mark.asyncio
async def test_fetch_xauusd_realistic_price():
    """XAUUSD harus generate harga di kisaran realistis gold."""
    service = MockForexService()
    candles = await service.fetch_candles("XAUUSD", "1h", limit=10)
    closes = [c.close for c in candles]
    # Harga gold harus di kisaran 1500–3500 USD
    assert all(1500 < c < 3500 for c in closes), f"Unrealistic prices: {closes}"


@pytest.mark.asyncio
async def test_fetch_all_supported_symbols():
    """Semua symbol yang didukung harus bisa di-fetch tanpa error."""
    service = MockForexService()
    symbols = await service.get_available_symbols()
    assert len(symbols) > 0

    for symbol in symbols:
        candles = await service.fetch_candles(symbol, "1h", limit=10)
        assert len(candles) == 10, f"Failed for {symbol}"


@pytest.mark.asyncio
async def test_dataframe_conversion():
    """Candles harus bisa dikonversi ke DataFrame dengan benar."""
    service = MockForexService()
    candles = await service.fetch_candles("GBPUSD", "1h", limit=20)
    df = service.ohlcv_to_dataframe(candles)

    assert len(df) == 20
    assert list(df.columns) == ["open", "high", "low", "close", "volume"]
    assert df.index.name == "datetime"


@pytest.mark.asyncio
async def test_invalid_symbol_raises():
    """Symbol tidak dikenal harus raise ValueError."""
    service = MockForexService()
    with pytest.raises(ValueError, match="tidak dikenali"):
        await service.fetch_candles("FAKEPAIR", "1h", limit=10)


@pytest.mark.asyncio
async def test_invalid_timeframe_raises():
    """Timeframe tidak dikenal harus raise ValueError."""
    service = MockForexService()
    with pytest.raises(ValueError, match="Unsupported timeframe"):
        await service.fetch_candles("EURUSD", "999x", limit=10)


@pytest.mark.asyncio
async def test_ohlcv_integrity():
    """High harus selalu >= Low, High >= Open, High >= Close."""
    service = MockForexService()
    candles = await service.fetch_candles("USDJPY", "1h", limit=100)
    for c in candles:
        assert c.high >= c.low, f"High < Low: {c}"
        assert c.high >= c.open, f"High < Open: {c}"
        assert c.high >= c.close, f"High < Close: {c}"
        assert c.low <= c.open, f"Low > Open: {c}"
        assert c.low <= c.close, f"Low > Close: {c}"