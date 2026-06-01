from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import FactorScore, ModelPortfolioPosition, RebalanceRun, StrategyConfig, Ticker
from app.schemas import RebalanceRequest
from app.services.explanation_service import build_position_explanation
from app.services.factor_engine import (
    compute_final_score,
    compute_momentum_factors,
    compute_quality_factors,
    compute_risk_factors,
    compute_trend_factors,
    rank_zscore,
)
from app.services.fundamentals_service import get_fundamentals_frame, get_latest_fundamentals_source
from app.services.price_service import ensure_price_history, get_latest_price_source, get_price_frame
from app.services.universe_service import get_active_universe


def ensure_default_strategy_config(db: Session) -> StrategyConfig:
    config = db.scalar(select(StrategyConfig).where(StrategyConfig.name == "Default Porterhouse Inspired"))
    if config is None:
        config = StrategyConfig(
            name="Default Porterhouse Inspired",
            description="Transparent public-rules approximation of a large-cap momentum plus quality model.",
            target_positions=25,
            min_positions=10,
            max_positions=50,
            momentum_weight=0.60,
            quality_weight=0.25,
            trend_weight=0.10,
            risk_weight=0.05,
            max_position_weight=0.05,
            max_sector_weight=0.30,
            cash_proxy="SGOV",
        )
        db.add(config)
        db.commit()
        db.refresh(config)
    return config


def _get_config(db: Session, config_id: int | None) -> StrategyConfig:
    if config_id is None:
        return ensure_default_strategy_config(db)
    config = db.get(StrategyConfig, config_id)
    if config is None:
        raise ValueError(f"Strategy config {config_id} not found")
    return config


def _average_dollar_volume(price_df: pd.DataFrame) -> float | None:
    if price_df.empty or len(price_df) < 20:
        return None
    recent = price_df.tail(60).copy()
    recent["dollar_volume"] = recent["adjusted_close"].astype(float) * recent["volume"].astype(float)
    return float(recent["dollar_volume"].mean())


def _derive_market_cap(
    stored_market_cap: float | None,
    price_df: pd.DataFrame,
    fundamentals_df: pd.DataFrame,
) -> float | None:
    if stored_market_cap is not None:
        return float(stored_market_cap)
    if price_df.empty or fundamentals_df.empty or "shares_outstanding" not in fundamentals_df.columns:
        return None

    latest_price_series = pd.to_numeric(price_df["adjusted_close"], errors="coerce").dropna()
    latest_shares_series = pd.to_numeric(fundamentals_df["shares_outstanding"], errors="coerce").dropna()
    if latest_price_series.empty or latest_shares_series.empty:
        return None
    return float(latest_price_series.iloc[-1] * latest_shares_series.iloc[-1])


def build_scored_universe(db: Session, rebalance_date: date, universe_name: str, config: StrategyConfig) -> pd.DataFrame:
    settings = get_settings()
    memberships = get_active_universe(db, universe_name)
    rows: list[dict[str, Any]] = []
    lookback_start = rebalance_date - timedelta(days=450)

    for membership in memberships:
        if membership.ticker == config.cash_proxy:
            continue
        ensure_price_history(
            db,
            membership.ticker,
            lookback_start,
            rebalance_date,
            allow_synthetic_fallback=settings.allow_synthetic_fallback,
        )
        price_source = get_latest_price_source(
            db,
            membership.ticker,
            rebalance_date,
            include_synthetic=settings.allow_synthetic_fallback,
        )
        if price_source is None and not settings.allow_synthetic_fallback:
            continue
        fundamentals_source = get_latest_fundamentals_source(db, membership.ticker, rebalance_date)
        price_df = get_price_frame(
            db,
            membership.ticker,
            lookback_start,
            rebalance_date,
            source=price_source,
            include_synthetic=settings.allow_synthetic_fallback,
        )
        fundamentals_df = get_fundamentals_frame(db, membership.ticker, source=fundamentals_source)
        ticker_row = db.scalar(select(Ticker).where(Ticker.ticker == membership.ticker))
        fundamentals_for_date = fundamentals_df
        if not fundamentals_df.empty and "period_end_date" in fundamentals_df.columns:
            fundamentals_for_date = fundamentals_df.copy()
            fundamentals_for_date["period_end_date"] = pd.to_datetime(fundamentals_for_date["period_end_date"])
            fundamentals_for_date = fundamentals_for_date.loc[
                fundamentals_for_date["period_end_date"] <= pd.Timestamp(rebalance_date)
            ]
        market_cap = _derive_market_cap(
            ticker_row.market_cap if ticker_row else membership.market_cap,
            price_df,
            fundamentals_for_date,
        )

        momentum = compute_momentum_factors(price_df, rebalance_date)
        trend = compute_trend_factors(price_df, rebalance_date)
        risk = compute_risk_factors(price_df, rebalance_date)
        quality = compute_quality_factors(fundamentals_df, rebalance_date)

        rows.append(
            {
                "ticker": membership.ticker,
                "company_name": ticker_row.company_name if ticker_row else membership.ticker,
                "sector": ticker_row.sector if ticker_row else membership.sector,
                "market_cap": market_cap,
                "price_data_source": price_source,
                "fundamentals_source": fundamentals_source,
                "average_dollar_volume_60d": _average_dollar_volume(price_df),
                **momentum,
                **trend,
                **risk,
                **quality,
            }
        )

    factors_df = pd.DataFrame(rows)
    if factors_df.empty:
        return factors_df

    factors_df["price_momentum_score"] = (
        0.50 * rank_zscore(factors_df["mom_12_1"])
        + 0.30 * rank_zscore(factors_df["mom_6_1"])
        + 0.20 * rank_zscore(factors_df["mom_3m"])
    )
    factors_df["quality_score"] = (
        0.25 * rank_zscore(factors_df["revenue_growth_yoy"])
        + 0.25 * rank_zscore(factors_df["eps_growth_yoy"])
        + 0.20 * rank_zscore(factors_df["free_cash_flow_margin"])
        + 0.15 * factors_df["free_cash_flow_positive"].eq(True).astype(float)
        + 0.15 * factors_df["net_income_positive"].eq(True).astype(float)
    )
    factors_df["risk_score"] = -1 * rank_zscore(factors_df["realized_vol_126d"])
    factors_df["final_score"] = compute_final_score(factors_df, config)
    factors_df["passed_filters"] = False
    factors_df["filter_failure_reason"] = ""
    return apply_filters(factors_df, settings)


def apply_filters(factors_df: pd.DataFrame, settings: Any) -> pd.DataFrame:
    def evaluate_row(row: pd.Series) -> tuple[bool, str]:
        reasons: list[str] = []
        if pd.isna(row.get("market_cap")) or float(row["market_cap"]) < settings.min_market_cap:
            reasons.append("market_cap_below_threshold")
        if pd.isna(row.get("average_dollar_volume_60d")) or float(row["average_dollar_volume_60d"]) < settings.min_average_dollar_volume_60d:
            reasons.append("low_average_dollar_volume")
        if pd.isna(row.get("mom_12_1")):
            reasons.append("missing_12_1_momentum")
        if not bool(row.get("price_above_sma_200")):
            reasons.append("price_below_sma_200")
        if bool(row.get("fundamentals_complete")) and row.get("free_cash_flow_positive") is False:
            reasons.append("negative_free_cash_flow")
        if bool(row.get("fundamentals_complete")) and row.get("net_income_positive") is False:
            reasons.append("negative_net_income")
        return len(reasons) == 0, ", ".join(reasons)

    evaluations = factors_df.apply(evaluate_row, axis=1)
    factors_df["passed_filters"] = evaluations.apply(lambda item: item[0])
    factors_df["filter_failure_reason"] = evaluations.apply(lambda item: item[1] or None)
    return factors_df


def calculate_target_weights(selected_df: pd.DataFrame, config: StrategyConfig) -> pd.Series:
    if selected_df.empty:
        return pd.Series(dtype=float)
    equal_weight = 1.0 / len(selected_df)
    capped_weight = min(equal_weight, config.max_position_weight)
    return pd.Series([capped_weight] * len(selected_df), index=selected_df.index, dtype=float)


def select_portfolio(scored_df: pd.DataFrame, config: StrategyConfig) -> tuple[pd.DataFrame, float]:
    eligible = scored_df.loc[scored_df["passed_filters"]].sort_values("final_score", ascending=False).head(config.max_positions)
    selected = eligible.head(config.target_positions).copy().reset_index(drop=True)
    if selected.empty:
        return selected, 1.0
    selected["rank"] = range(1, len(selected) + 1)
    weights = calculate_target_weights(selected, config)
    selected["target_weight"] = weights.values
    cash_weight = max(0.0, 1.0 - float(selected["target_weight"].sum()))
    return selected, cash_weight


def calculate_turnover(previous_positions: dict[str, float], new_positions: dict[str, float]) -> float:
    tickers = set(previous_positions) | set(new_positions)
    gross = sum(abs(previous_positions.get(ticker, 0.0) - new_positions.get(ticker, 0.0)) for ticker in tickers)
    return gross / 2


def _latest_rebalance_run(db: Session, universe_name: str) -> RebalanceRun | None:
    stmt = select(RebalanceRun).where(RebalanceRun.universe_name == universe_name).order_by(RebalanceRun.rebalance_date.desc())
    return db.scalar(stmt)


def _latest_positions_map(db: Session, rebalance_run_id: int | None) -> dict[str, float]:
    if rebalance_run_id is None:
        return {}
    stmt = select(ModelPortfolioPosition).where(
        ModelPortfolioPosition.rebalance_run_id == rebalance_run_id,
        ModelPortfolioPosition.action.in_(["ADD", "KEEP"]),
    )
    rows = list(db.scalars(stmt).all())
    return {row.ticker: row.target_weight for row in rows}


def run_rebalance(db: Session, request: RebalanceRequest) -> RebalanceRun:
    config = _get_config(db, request.config_id)
    scored_df = build_scored_universe(db, request.rebalance_date, request.universe_name, config)
    selected_df, cash_weight = select_portfolio(scored_df, config)

    latest_run = _latest_rebalance_run(db, request.universe_name)
    previous_positions = _latest_positions_map(db, latest_run.id if latest_run else None)
    new_positions = (
        dict(zip(selected_df["ticker"], selected_df["target_weight"], strict=False)) if not selected_df.empty else {}
    )
    turnover = calculate_turnover(previous_positions, new_positions)

    rebalance_run = RebalanceRun(
        strategy_config_id=config.id,
        rebalance_date=request.rebalance_date,
        universe_name=request.universe_name,
        status="completed",
        cash_weight=cash_weight,
        turnover=turnover,
        notes=(
            "This backtest uses the currently available universe and may have survivorship bias. Results are for research only."
        ),
    )
    db.add(rebalance_run)
    db.commit()
    db.refresh(rebalance_run)

    for _, row in scored_df.iterrows():
        db.add(
            FactorScore(
                rebalance_run_id=rebalance_run.id,
                ticker=row["ticker"],
                rebalance_date=request.rebalance_date,
                mom_12_1=row.get("mom_12_1"),
                mom_6_1=row.get("mom_6_1"),
                mom_3m=row.get("mom_3m"),
                mom_1m=row.get("mom_1m"),
                sma_50=row.get("sma_50"),
                sma_200=row.get("sma_200"),
                realized_vol_126d=row.get("realized_vol_126d"),
                revenue_growth_yoy=row.get("revenue_growth_yoy"),
                eps_growth_yoy=row.get("eps_growth_yoy"),
                free_cash_flow_margin=row.get("free_cash_flow_margin"),
                liabilities_to_assets=row.get("liabilities_to_assets"),
                price_momentum_score=float(row.get("price_momentum_score", 0.0)),
                quality_score=float(row.get("quality_score", 0.0)),
                trend_score=float(row.get("trend_score", 0.0)),
                risk_score=float(row.get("risk_score", 0.0)),
                final_score=float(row.get("final_score", 0.0)),
                passed_filters=bool(row.get("passed_filters")),
                filter_failure_reason=row.get("filter_failure_reason"),
            )
        )

    selected_rows = selected_df.to_dict(orient="records") if not selected_df.empty else []
    previous_selected = set(previous_positions)
    current_selected = {row["ticker"] for row in selected_rows}

    for row in selected_rows:
        action = "KEEP" if row["ticker"] in previous_selected else "ADD"
        db.add(
            ModelPortfolioPosition(
                rebalance_run_id=rebalance_run.id,
                ticker=row["ticker"],
                target_weight=float(row["target_weight"]),
                rank=int(row["rank"]),
                action=action,
                explanation_short=build_position_explanation(row, action),
            )
        )

    for removed_ticker in sorted(previous_selected - current_selected):
        db.add(
            ModelPortfolioPosition(
                rebalance_run_id=rebalance_run.id,
                ticker=removed_ticker,
                target_weight=0.0,
                rank=None,
                action="REMOVE",
                explanation_short=f"{removed_ticker} left the model because it no longer ranked inside the selected group.",
            )
        )

    if cash_weight > 0:
        db.add(
            ModelPortfolioPosition(
                rebalance_run_id=rebalance_run.id,
                ticker=config.cash_proxy,
                target_weight=float(cash_weight),
                rank=None,
                action="CASH",
                explanation_short="Residual capital was assigned to the cash or Treasury proxy.",
            )
        )

    db.commit()
    return rebalance_run
