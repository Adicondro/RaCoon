from fastapi import APIRouter
from app.services.market_data.binance_service import BinanceMarketDataService

router = APIRouter(prefix="/debug", tags=["debug"])

@router.get("/fetch-btc")
async def debug_fetch_btc():
    service = BinanceMarketDataService()
    try:
        candles = await service.fetch_candles("BTCUSDT", "1h", limit=5)
        return {
            "symbol": "BTCUSDT",
            "candles": [
                {
                    "timestamp": c.timestamp,
                    "close": c.close,
                    "volume": c.volume,
                }
                for c in candles
            ]
        }
    finally:
        await service.close()