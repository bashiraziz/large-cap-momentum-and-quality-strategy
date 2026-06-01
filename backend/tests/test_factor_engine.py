from datetime import date

import pandas as pd

from app.services.factor_engine import (
    compute_final_score,
    compute_momentum_factors,
    compute_quality_factors,
    compute_trend_factors,
    rank_zscore,
)


class DummyConfig:
    momentum_weight = 0.60
    quality_weight = 0.25
    trend_weight = 0.10
    risk_weight = 0.05


def test_rank_zscore_handles_nulls() -> None:
    series = pd.Series([1.0, None, 3.0, 2.0])
    result = rank_zscore(series)
    assert len(result) == 4
    assert result.isna().sum() == 0
    assert result.iloc[1] == 0.0


def test_momentum_factor_calculation() -> None:
    dates = pd.bdate_range("2024-01-01", periods=300)
    df = pd.DataFrame({"date": dates, "adjusted_close": range(100, 400), "close": range(100, 400)})
    factors = compute_momentum_factors(df, date(2025, 2, 28))
    assert factors["mom_12_1"] is not None
    assert factors["mom_6_1"] is not None
    assert factors["mom_3m"] is not None


def test_trend_score_calculation() -> None:
    dates = pd.bdate_range("2024-01-01", periods=260)
    df = pd.DataFrame({"date": dates, "adjusted_close": range(100, 360), "close": range(100, 360)})
    factors = compute_trend_factors(df, date(2024, 12, 31))
    assert factors["trend_score"] == 1.0


def test_final_score_weighting() -> None:
    frame = pd.DataFrame(
        [
            {"price_momentum_score": 1.0, "quality_score": 2.0, "trend_score": 1.0, "risk_score": -1.0},
        ]
    )
    result = compute_final_score(frame, DummyConfig())
    assert round(float(result.iloc[0]), 4) == 1.15


def test_quality_factors_tolerate_missing_free_cash_flow() -> None:
    frame = pd.DataFrame(
        [
            {
                "period_end_date": pd.Timestamp("2023-12-31"),
                "revenue": 1000.0,
                "net_income": 100.0,
                "eps": 1.0,
                "operating_cash_flow": 150.0,
                "free_cash_flow": None,
            },
            {
                "period_end_date": pd.Timestamp("2024-12-31"),
                "revenue": 1100.0,
                "net_income": 120.0,
                "eps": 1.2,
                "operating_cash_flow": 180.0,
                "free_cash_flow": None,
            },
        ]
    )

    factors = compute_quality_factors(frame, date(2025, 1, 31))

    assert round(float(factors["revenue_growth_yoy"]), 4) == 0.1
    assert round(float(factors["eps_growth_yoy"]), 4) == 0.2
    assert factors["operating_cash_flow_margin"] is not None
    assert factors["free_cash_flow_margin"] is None
    assert factors["liabilities_to_assets"] is None
    assert factors["fundamentals_complete"] is False


def test_quality_factors_compute_liabilities_to_assets() -> None:
    frame = pd.DataFrame(
        [
            {
                "period_end_date": pd.Timestamp("2024-12-31"),
                "revenue": 1100.0,
                "net_income": 120.0,
                "eps": 1.2,
                "operating_cash_flow": 180.0,
                "free_cash_flow": 90.0,
                "total_assets": 1000.0,
                "total_liabilities": 420.0,
            },
        ]
    )

    factors = compute_quality_factors(frame, date(2025, 1, 31))

    assert round(float(factors["liabilities_to_assets"]), 4) == 0.42
