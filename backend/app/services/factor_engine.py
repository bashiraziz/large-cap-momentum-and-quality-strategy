from __future__ import annotations

from datetime import date
from typing import Any

import numpy as np
import pandas as pd


def rank_zscore(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.dropna()
    if valid.empty:
        return pd.Series(np.zeros(len(series)), index=series.index, dtype=float)
    ranked = valid.rank(method="average", pct=True)
    std = float(ranked.std(ddof=0))
    if std == 0:
        transformed = pd.Series(0.0, index=valid.index)
    else:
        transformed = (ranked - float(ranked.mean())) / std
    result = pd.Series(0.0, index=series.index, dtype=float)
    result.loc[transformed.index] = transformed.astype(float)
    return result


def _prepare_price_window(price_df: pd.DataFrame, rebalance_date: date) -> pd.DataFrame:
    if price_df.empty:
        return pd.DataFrame()
    frame = price_df.copy()
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.loc[frame["date"] <= pd.Timestamp(rebalance_date)].sort_values("date").reset_index(drop=True)
    if "adjusted_close" not in frame.columns:
        frame["adjusted_close"] = frame["close"]
    return frame


def compute_momentum_factors(price_df: pd.DataFrame, rebalance_date: date) -> dict[str, float | None]:
    frame = _prepare_price_window(price_df, rebalance_date)
    if frame.empty:
        return {"mom_12_1": None, "mom_6_1": None, "mom_3m": None, "mom_1m": None}
    close = frame["adjusted_close"].astype(float).reset_index(drop=True)
    current_index = len(close) - 1

    def value_at(offset: int) -> float | None:
        index = current_index - offset
        if index < 0:
            return None
        return float(close.iloc[index])

    current = value_at(0)
    lag_21 = value_at(21)
    lag_63 = value_at(63)
    lag_126 = value_at(126)
    lag_252 = value_at(252)

    return {
        "mom_12_1": (lag_21 / lag_252 - 1) if lag_21 and lag_252 else None,
        "mom_6_1": (lag_21 / lag_126 - 1) if lag_21 and lag_126 else None,
        "mom_3m": (current / lag_63 - 1) if current and lag_63 else None,
        "mom_1m": (current / lag_21 - 1) if current and lag_21 else None,
    }


def compute_trend_factors(price_df: pd.DataFrame, rebalance_date: date) -> dict[str, float | bool | None]:
    frame = _prepare_price_window(price_df, rebalance_date)
    if frame.empty:
        return {
            "sma_50": None,
            "sma_200": None,
            "price_above_sma_200": False,
            "sma_50_above_sma_200": False,
            "trend_score": 0.0,
        }
    close = frame["adjusted_close"].astype(float)
    sma_50 = float(close.tail(50).mean()) if len(close) >= 50 else None
    sma_200 = float(close.tail(200).mean()) if len(close) >= 200 else None
    current = float(close.iloc[-1])
    price_above_sma_200 = bool(sma_200 is not None and current > sma_200)
    sma_50_above_sma_200 = bool(sma_50 is not None and sma_200 is not None and sma_50 > sma_200)
    confirmations = int(price_above_sma_200) + int(sma_50_above_sma_200)
    trend_score = 1.0 if confirmations == 2 else 0.5 if confirmations == 1 else 0.0
    return {
        "sma_50": sma_50,
        "sma_200": sma_200,
        "price_above_sma_200": price_above_sma_200,
        "sma_50_above_sma_200": sma_50_above_sma_200,
        "trend_score": trend_score,
    }


def compute_risk_factors(price_df: pd.DataFrame, rebalance_date: date) -> dict[str, float | None]:
    frame = _prepare_price_window(price_df, rebalance_date)
    if frame.empty or len(frame) < 30:
        return {"realized_vol_126d": None, "max_drawdown_126d": None}
    close = frame["adjusted_close"].astype(float)
    window = close.tail(126)
    returns = window.pct_change().dropna()
    realized_vol = float(returns.std(ddof=0) * np.sqrt(252)) if not returns.empty else None
    running_max = window.cummax()
    drawdowns = window / running_max - 1
    max_drawdown = float(drawdowns.min()) if not drawdowns.empty else None
    return {"realized_vol_126d": realized_vol, "max_drawdown_126d": max_drawdown}


def compute_quality_factors(fundamentals_df: pd.DataFrame, rebalance_date: date) -> dict[str, Any]:
    if fundamentals_df.empty:
        return {
            "revenue_growth_yoy": None,
            "eps_growth_yoy": None,
            "operating_cash_flow_positive": None,
            "free_cash_flow_positive": None,
            "operating_cash_flow_margin": None,
            "free_cash_flow_margin": None,
            "liabilities_to_assets": None,
            "net_income_positive": None,
            "fundamentals_complete": False,
        }
    frame = fundamentals_df.copy()
    frame["period_end_date"] = pd.to_datetime(frame["period_end_date"])
    frame = frame.loc[frame["period_end_date"] <= pd.Timestamp(rebalance_date)].sort_values("period_end_date")
    if frame.empty:
        return {
            "revenue_growth_yoy": None,
            "eps_growth_yoy": None,
            "operating_cash_flow_positive": None,
            "free_cash_flow_positive": None,
            "operating_cash_flow_margin": None,
            "free_cash_flow_margin": None,
            "liabilities_to_assets": None,
            "net_income_positive": None,
            "fundamentals_complete": False,
        }

    latest = frame.iloc[-1]
    prior = frame.iloc[-2] if len(frame) >= 2 else None

    def growth(current: float | None, previous: float | None) -> float | None:
        if current is None or previous in {None, 0}:
            return None
        return float(current / previous - 1)

    revenue = latest.get("revenue")
    free_cash_flow = latest.get("free_cash_flow")
    operating_cash_flow = latest.get("operating_cash_flow")
    net_income = latest.get("net_income")
    eps = latest.get("eps")
    total_assets = latest.get("total_assets")
    total_liabilities = latest.get("total_liabilities")
    prior_revenue = None if prior is None else prior.get("revenue")
    prior_eps = None if prior is None else prior.get("eps")

    return {
        "revenue_growth_yoy": growth(revenue, prior_revenue),
        "eps_growth_yoy": growth(eps, prior_eps),
        "operating_cash_flow_positive": None if pd.isna(operating_cash_flow) else bool(operating_cash_flow > 0),
        "free_cash_flow_positive": None if pd.isna(free_cash_flow) else bool(free_cash_flow > 0),
        "operating_cash_flow_margin": (
            None
            if pd.isna(revenue) or revenue == 0 or pd.isna(operating_cash_flow)
            else float(operating_cash_flow / revenue)
        ),
        "free_cash_flow_margin": (
            None
            if pd.isna(revenue) or revenue == 0 or pd.isna(free_cash_flow)
            else float(free_cash_flow / revenue)
        ),
        "liabilities_to_assets": (
            None
            if pd.isna(total_assets) or total_assets == 0 or pd.isna(total_liabilities)
            else float(total_liabilities / total_assets)
        ),
        "net_income_positive": None if pd.isna(net_income) else bool(net_income > 0),
        "fundamentals_complete": bool(not pd.isna(revenue) and not pd.isna(free_cash_flow) and not pd.isna(net_income)),
    }


def compute_final_score(factors_df: pd.DataFrame, config: Any) -> pd.Series:
    return (
        getattr(config, "momentum_weight", 0.60) * factors_df["price_momentum_score"].fillna(0)
        + getattr(config, "quality_weight", 0.25) * factors_df["quality_score"].fillna(0)
        + getattr(config, "trend_weight", 0.10) * factors_df["trend_score"].fillna(0)
        + getattr(config, "risk_weight", 0.05) * factors_df["risk_score"].fillna(0)
    )
