from datetime import date

import pandas as pd

from app.services.backtest_engine import calculate_metrics, get_month_end_rebalance_dates


def test_backtest_metrics_basic() -> None:
    dates = pd.bdate_range("2024-01-01", periods=60)
    values = [100_000 * (1 + 0.001) ** i for i in range(len(dates))]
    equity_curve = pd.DataFrame(
        {
            "date": dates,
            "portfolio_value": values,
            "cash_weight": [0.1] * len(dates),
        }
    )
    metrics = calculate_metrics(equity_curve, turnovers=[0.1, 0.2], holdings_counts=[20, 22])
    assert metrics["total_return"] > 0
    assert metrics["number_of_rebalances"] == 2


def test_month_end_rebalance_dates() -> None:
    dates = get_month_end_rebalance_dates(date(2024, 1, 1), date(2024, 3, 31))
    assert dates == [date(2024, 1, 31), date(2024, 2, 29), date(2024, 3, 29)]
