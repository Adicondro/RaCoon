"""
Market Data Provider Factory.

Satu tempat untuk resolve provider yang tepat berdasarkan category.
Jobs dan routes tidak perlu tahu implementasi detail provider.

Tambah provider baru di sini — tidak perlu ubah jobs.py atau routes.
"""

from app.core.constants import AssetCategory
from app.core.logger import logger
from app.services.market_data.base_market_data_service import BaseMarketDataService
from app.services.market_data.binance_service import BinanceMarketDataService
from app.services.market_data.forex_service import MockForexService


def get_market_data_provider(category: str) -> BaseMarketDataService:
    """
    Return provider yang sesuai untuk category asset.

    Args:
        category: nilai dari AssetCategory enum ("crypto" atau "forex").

    Returns:
        Instance provider yang implement BaseMarketDataService.

    Raises:
        ValueError: jika category tidak dikenali.
    """
    if category == AssetCategory.CRYPTO.value:
        logger.debug("Provider: BinanceMarketDataService")
        return BinanceMarketDataService()

    if category == AssetCategory.FOREX.value:
        logger.debug("Provider: MockForexService")
        return MockForexService()

    raise ValueError(
        f"Tidak ada provider untuk category '{category}'. "
        f"Tersedia: {[c.value for c in AssetCategory]}"
    )