"""
Scheduler jobs.
Pipeline utama menggunakan provider factory —
tidak ada hardcode Binance di sini.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.database.session import async_session_factory
from app.repositories.snapshot_repository import SnapshotRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.services.engines.anomaly_engine import AnomalyResult, run_anomaly_engine
from app.services.engines.regime_engine import run_regime_engine
from app.services.engines.scoring_engine import compute_anomaly_score
from app.services.indicators.breakout import compute_breakout_quality
from app.services.indicators.relative_strength import compute_relative_strength
from app.services.indicators.volatility import compute_atr_ratio, compute_realized_volatility
from app.services.indicators.volume import compute_volume_zscore
from app.services.market_data.provider_factory import get_market_data_provider

CANDLE_LIMIT = 150


async def _process_workspace(
    workspace_id: int,
    workspace_name: str,
    category: str,
    timeframe: str,
    symbols: list[str],
    db: AsyncSession,
) -> None:
    """
    Proses satu workspace: fetch → indicators → engines → save.
    Provider dipilih otomatis berdasarkan category.
    """
    logger.info(
        f"Processing workspace '{workspace_name}' "
        f"[{category}] {symbols}"
    )

    try:
        provider = get_market_data_provider(category)
    except ValueError as e:
        logger.warning(f"Skipping workspace '{workspace_name}': {e}")
        return

    anomaly_results: list[AnomalyResult] = []

    try:
        # ── Fetch semua candles ───────────────────────────────────────────────
        symbol_dfs = {}
        for symbol in symbols:
            try:
                candles = await provider.fetch_candles(
                    symbol, timeframe, limit=CANDLE_LIMIT
                )
                df = provider.ohlcv_to_dataframe(candles)
                symbol_dfs[symbol] = df
                logger.debug(f"  Fetched {len(df)} candles for {symbol}")
            except Exception as e:
                logger.error(f"  Failed to fetch {symbol}: {e}")
                continue

        if not symbol_dfs:
            logger.error(
                f"No data fetched for workspace '{workspace_name}' — skipping"
            )
            return

        benchmark_symbol = symbols[0]
        benchmark_df = symbol_dfs.get(benchmark_symbol)

        # ── Indicators + anomaly engine per asset ─────────────────────────────
        for symbol, df in symbol_dfs.items():
            try:
                volume_zscore = compute_volume_zscore(df, window=20)
                atr_ratio = compute_atr_ratio(df, period=14, window=50)
                realized_vol = compute_realized_volatility(df, window=20)

                if benchmark_df is not None and symbol != benchmark_symbol:
                    rs_value = compute_relative_strength(df, benchmark_df, window=20)
                else:
                    rs_value = 0.0

                breakout_result = compute_breakout_quality(
                    df, lookback=20, volume_window=20
                )

                result = run_anomaly_engine(
                    symbol=symbol,
                    volume_zscore=volume_zscore,
                    atr_ratio=atr_ratio,
                    realized_volatility=realized_vol,
                    rs_value=rs_value,
                    breakout_result=breakout_result,
                )

                score = compute_anomaly_score(result)
                logger.info(
                    f"  {symbol}: score={score} "
                    f"vol={result.volume_anomaly.value} "
                    f"vola={result.volatility_state.value}"
                )
                anomaly_results.append(result)

            except Exception as e:
                logger.error(f"  Indicator error for {symbol}: {e}")
                continue

        if not anomaly_results:
            logger.error(
                f"No anomaly results for '{workspace_name}' — skipping save"
            )
            return

        # ── Regime engine ─────────────────────────────────────────────────────
        regime_result = run_regime_engine(anomaly_results)
        logger.info(
            f"  Regime: {regime_result.regime.value} | "
            f"Breadth: {regime_result.breadth_state.value} | "
            f"Reliability: {regime_result.breakout_reliability.value}"
        )

        # ── Persist ───────────────────────────────────────────────────────────
        repo = SnapshotRepository(db)
        await repo.save_asset_snapshots(workspace_id, timeframe, anomaly_results)
        await repo.save_regime_snapshot(workspace_id, regime_result)
        logger.info(f"  Saved snapshots for workspace '{workspace_name}'")

    finally:
        await provider.close()


async def run_radar_pipeline() -> None:
    """
    Job utama scheduler.
    Error satu workspace tidak menghentikan workspace lain.
    """
    logger.info("=== Radar pipeline started ===")

    async with async_session_factory() as db:
        workspace_repo = WorkspaceRepository(db)
        workspaces = await workspace_repo.get_all()

        if not workspaces:
            logger.info("No active workspaces found — pipeline idle")
            return

        for ws in workspaces:
            try:
                await _process_workspace(
                    workspace_id=ws.id,
                    workspace_name=ws.name,
                    category=ws.category,
                    timeframe=ws.timeframe,
                    symbols=ws.symbols_list(),
                    db=db,
                )
            except Exception as e:
                logger.error(
                    f"Pipeline error for workspace '{ws.name}': {e}"
                )
                continue

    logger.info("=== Radar pipeline finished ===")