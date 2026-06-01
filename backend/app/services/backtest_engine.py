from __future__ import annotations

from datetime import date, timedelta
from math import sqrt

import numpy as np
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import BacktestEquityCurve, BacktestRun
from app.schemas import BacktestRequest
from app.services.price_service import ensure_price_history, get_price_frame
from app.services.strategy_engine import _get_config, build_scored_universe, calculate_turnover, select_portfolio


def get_month_end_rebalance_dates(start_date: date, end_date: date) -> list[date]:
    return [ts.date() for ts in pd.date_range(start_date, end_date, freq="BME")]


def _price_return_matrix(db: Session, tickers: list[str], start_date: date, end_date: date) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for ticker in tickers:
        ensure_price_history(db, ticker, start_date - timedelta(days=3), end_date)
        frame = get_price_frame(db, ticker, start_date - timedelta(days=3), end_date)
        if frame.empty:
            continue
        sub = frame[["date", "adjusted_close"]].copy()
        sub["date"] = pd.to_datetime(sub["date"])
        sub = sub.rename(columns={"adjusted_close": ticker}).set_index("date")
        frames.append(sub)
    if not frames:
        return pd.DataFrame()
    prices = pd.concat(frames, axis=1).sort_index().ffill().dropna(how="all")
    returns = prices.pct_change().fillna(0.0)
    return returns.loc[(returns.index.date >= start_date) & (returns.index.date <= end_date)]


def calculate_metrics(equity_curve: pd.DataFrame, turnovers: list[float], holdings_counts: list[int]) -> dict:
    if equity_curve.empty:
        return {}
    daily_returns = equity_curve["portfolio_value"].pct_change().dropna()
    total_return = float(equity_curve["portfolio_value"].iloc[-1] / equity_curve["portfolio_value"].iloc[0] - 1)
    num_days = max(len(equity_curve), 1)
    cagr = float((1 + total_return) ** (252 / num_days) - 1) if total_return > -1 else -1.0
    annualized_vol = float(daily_returns.std(ddof=0) * sqrt(252)) if not daily_returns.empty else 0.0
    sharpe = float((daily_returns.mean() * 252) / annualized_vol) if annualized_vol else 0.0
    monthly = equity_curve.set_index("date")["portfolio_value"].resample("ME").last().pct_change().dropna()
    downside = daily_returns[daily_returns < 0]
    sortino = float((daily_returns.mean() * 252) / (downside.std(ddof=0) * sqrt(252))) if len(downside) > 1 else 0.0
    rolling_peak = equity_curve["portfolio_value"].cummax()
    drawdown = equity_curve["portfolio_value"] / rolling_peak - 1
    return {
        "total_return": total_return,
        "CAGR": cagr,
        "annualized_volatility": annualized_vol,
        "Sharpe_ratio": sharpe,
        "Sortino_ratio": sortino,
        "max_drawdown": float(drawdown.min()),
        "monthly_win_rate": float((monthly > 0).mean()) if not monthly.empty else 0.0,
        "best_month": float(monthly.max()) if not monthly.empty else 0.0,
        "worst_month": float(monthly.min()) if not monthly.empty else 0.0,
        "average_turnover": float(np.mean(turnovers)) if turnovers else 0.0,
        "cash_exposure_average": float(equity_curve["cash_weight"].mean()),
        "cash_exposure_max": float(equity_curve["cash_weight"].max()),
        "number_of_rebalances": len(turnovers),
        "average_holdings_count": float(np.mean(holdings_counts)) if holdings_counts else 0.0,
    }


def run_backtest(db: Session, request: BacktestRequest) -> BacktestRun:
    config = _get_config(db, request.config_id)
    if request.target_positions is not None:
        config.target_positions = request.target_positions
    if request.cash_proxy is not None:
        config.cash_proxy = request.cash_proxy

    rebalance_dates = get_month_end_rebalance_dates(request.start_date, request.end_date)
    benchmark_tickers = ["SPY", "IWB", "QQQ", config.cash_proxy]
    portfolio_snapshots: list[dict] = []
    portfolio_tickers: set[str] = set(benchmark_tickers)
    previous_weights: dict[str, float] = {}
    turnovers: list[float] = []
    holdings_counts: list[int] = []

    for rebalance_date in rebalance_dates:
        scored_df = build_scored_universe(db, rebalance_date, request.universe_name, config)
        selected_df, cash_weight = select_portfolio(scored_df, config)
        selected_rows = selected_df.to_dict(orient="records") if not selected_df.empty else []
        weights = {row["ticker"]: float(row["target_weight"]) for row in selected_rows}
        turnovers.append(calculate_turnover(previous_weights, weights))
        holdings_counts.append(len(weights))
        previous_weights = weights
        portfolio_tickers.update(weights.keys())
        portfolio_snapshots.append(
            {"rebalance_date": rebalance_date, "weights": weights, "cash_weight": cash_weight}
        )

    returns = _price_return_matrix(db, sorted(portfolio_tickers), request.start_date, request.end_date)
    if returns.empty:
        raise ValueError("No price history available for backtest")

    equity_points: list[dict] = []
    portfolio_value = request.initial_capital
    spy_value = request.initial_capital
    iwb_value = request.initial_capital
    qqq_value = request.initial_capital

    for index, snapshot in enumerate(portfolio_snapshots):
        current_date = snapshot["rebalance_date"]
        next_date = (
            portfolio_snapshots[index + 1]["rebalance_date"]
            if index + 1 < len(portfolio_snapshots)
            else request.end_date
        )
        period_returns = returns.loc[(returns.index.date >= current_date) & (returns.index.date <= next_date)]
        trading_cost = (request.transaction_cost_bps + request.slippage_bps) / 10_000 * turnovers[index]
        portfolio_value *= 1 - trading_cost

        for ts, day in period_returns.iterrows():
            weighted_return = sum(snapshot["weights"].get(ticker, 0.0) * float(day.get(ticker, 0.0)) for ticker in snapshot["weights"])
            cash_return = snapshot["cash_weight"] * float(day.get(config.cash_proxy, 0.0))
            portfolio_value *= 1 + weighted_return + cash_return
            spy_value *= 1 + float(day.get("SPY", 0.0))
            iwb_value *= 1 + float(day.get("IWB", 0.0))
            qqq_value *= 1 + float(day.get("QQQ", 0.0))
            equity_points.append(
                {
                    "date": ts.date(),
                    "portfolio_value": portfolio_value,
                    "benchmark_spy_value": spy_value,
                    "benchmark_iwb_value": iwb_value,
                    "benchmark_qqq_value": qqq_value,
                    "cash_weight": snapshot["cash_weight"],
                }
            )

    equity_curve = pd.DataFrame(equity_points)
    if equity_curve.empty:
        raise ValueError("Backtest produced no daily observations")
    equity_curve["drawdown"] = equity_curve["portfolio_value"] / equity_curve["portfolio_value"].cummax() - 1
    metrics = calculate_metrics(equity_curve, turnovers, holdings_counts)

    backtest_run = BacktestRun(
        strategy_config_id=config.id,
        start_date=request.start_date,
        end_date=request.end_date,
        initial_capital=request.initial_capital,
        transaction_cost_bps=request.transaction_cost_bps,
        slippage_bps=request.slippage_bps,
        status="completed",
        metrics_json=metrics,
    )
    db.add(backtest_run)
    db.commit()
    db.refresh(backtest_run)

    for row in equity_curve.to_dict(orient="records"):
        db.add(
            BacktestEquityCurve(
                backtest_run_id=backtest_run.id,
                date=row["date"],
                portfolio_value=float(row["portfolio_value"]),
                benchmark_spy_value=float(row["benchmark_spy_value"]),
                benchmark_iwb_value=float(row["benchmark_iwb_value"]),
                benchmark_qqq_value=float(row["benchmark_qqq_value"]),
                cash_weight=float(row["cash_weight"]),
                drawdown=float(row["drawdown"]),
            )
        )
    db.commit()
    return backtest_run
