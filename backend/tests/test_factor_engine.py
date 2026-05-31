from datetime import date

import pandas as pd

from app.services.factor_engine import (
    compute_final_score,
    compute_momentum_factors,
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
