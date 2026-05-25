"""
Relationships route.
Expose correlation antar asset dalam satu workspace.
Menjawab pertanyaan: asset mana yang bergerak bersama, mana yang diverging?
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.logger import logger
from app.repositories.workspace_repository import WorkspaceRepository
from app.services.indicators.correlation import (
    compute_correlation_shift,
    compute_rolling_correlation,
)
from app.services.market_data.binance_service import BinanceMarketDataService

router = APIRouter(prefix="/workspaces", tags=["relationships"])

CANDLE_LIMIT = 100


class PairCorrelation(BaseModel):
    asset_a: str
    asset_b: str
    correlation: float
    correlation_shift: float
    interpretation: str


class RelationshipsResponse(BaseModel):
    workspace_id: int
    workspace_name: str
    timeframe: str
    pairs: list[PairCorrelation]


def _interpret_correlation(corr: float, shift: float) -> str:
    """Terjemahkan angka korelasi ke kalimat yang berguna untuk trader."""
    if abs(corr) < 0.3:
        base = "Tidak ada korelasi signifikan"
    elif corr >= 0.7:
        base = "Korelasi positif kuat — bergerak bersama"
    elif corr >= 0.3:
        base = "Korelasi positif moderat"
    elif corr <= -0.7:
        base = "Korelasi negatif kuat — bergerak berlawanan"
    else:
        base = "Korelasi negatif moderat"

    if shift > 0.2:
        return f"{base} | Korelasi meningkat baru-baru ini (konvergensi)"
    elif shift < -0.2:
        return f"{base} | Korelasi menurun baru-baru ini (divergensi)"
    return base


@router.get("/{workspace_id}/relationships", response_model=RelationshipsResponse)
async def get_relationships(
    workspace_id: int,
    db: AsyncSession = Depends(get_db),
) -> RelationshipsResponse:
    """
    Hitung korelasi antar semua pasangan asset dalam workspace.

    Data di-fetch langsung dari Binance saat request —
    tidak bergantung pada snapshot DB karena korelasi
    lebih baik dihitung fresh setiap kali.

    Returns semua pair combination dengan:
    - Korelasi rolling 20 candle
    - Correlation shift (short vs long window)
    - Interpretasi human-readable
    """
    ws_repo = WorkspaceRepository(db)
    workspace = await ws_repo.get_by_id(workspace_id)
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} tidak ditemukan.",
        )

    symbols = workspace.symbols_list()
    if len(symbols) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Relationships membutuhkan minimal 2 symbols dalam workspace.",
        )

    # Fetch candles untuk semua symbols
    binance = BinanceMarketDataService()
    symbol_dfs = {}

    try:
        for symbol in symbols:
            try:
                candles = await binance.fetch_candles(
                    symbol, workspace.timeframe, limit=CANDLE_LIMIT
                )
                symbol_dfs[symbol] = binance.ohlcv_to_dataframe(candles)
            except Exception as e:
                logger.error(f"Failed to fetch {symbol} for relationships: {e}")
                continue
    finally:
        await binance.close()

    if len(symbol_dfs) < 2:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Tidak cukup data berhasil di-fetch dari Binance.",
        )

    # Hitung korelasi untuk semua pair combination
    pairs: list[PairCorrelation] = []
    symbol_list = list(symbol_dfs.keys())

    for i in range(len(symbol_list)):
        for j in range(i + 1, len(symbol_list)):
            sym_a = symbol_list[i]
            sym_b = symbol_list[j]
            df_a = symbol_dfs[sym_a]
            df_b = symbol_dfs[sym_b]

            try:
                corr = compute_rolling_correlation(df_a, df_b, window=20)
                shift = compute_correlation_shift(
                    df_a, df_b, short_window=10, long_window=30
                )
                pairs.append(
                    PairCorrelation(
                        asset_a=sym_a,
                        asset_b=sym_b,
                        correlation=round(corr, 4),
                        correlation_shift=round(shift, 4),
                        interpretation=_interpret_correlation(corr, shift),
                    )
                )
            except Exception as e:
                logger.error(f"Correlation error for {sym_a}/{sym_b}: {e}")
                continue

    return RelationshipsResponse(
        workspace_id=workspace_id,
        workspace_name=workspace.name,
        timeframe=workspace.timeframe,
        pairs=pairs,
    )