from types import SimpleNamespace

import pandas as pd

from app.services.strategy_engine import (
    _derive_market_cap,
    apply_filters,
    calculate_target_weights,
    calculate_turnover,
    select_portfolio,
)


def test_filter_logic_excludes_bad_trends() -> None:
    frame = pd.DataFrame(
        [
            {
                "ticker": "AAA",
                "market_cap": 20_000_000_000,
                "average_dollar_volume_60d": 100_000_000,
                "mom_12_1": 0.4,
                "price_above_sma_200": False,
                "fundamentals_complete": False,
            }
        ]
    )
    settings = SimpleNamespace(min_market_cap=10_000_000_000, min_average_dollar_volume_60d=25_000_000)
    filtered = apply_filters(frame, settings)
    assert not bool(filtered.iloc[0]["passed_filters"])


def test_portfolio_weight_sums_to_one() -> None:
    config = SimpleNamespace(target_positions=25, max_positions=50, max_position_weight=0.05)
    scored = pd.DataFrame(
        [{"ticker": f"T{i}", "passed_filters": True, "final_score": 100 - i} for i in range(25)]
    )
    selected, cash_weight = select_portfolio(scored, config)
    assert round(float(selected["target_weight"].sum() + cash_weight), 6) == 1.0


def test_cash_allocation_when_fewer_than_min_positions() -> None:
    config = SimpleNamespace(target_positions=25, max_positions=50, max_position_weight=0.05)
    scored = pd.DataFrame(
        [{"ticker": f"T{i}", "passed_filters": True, "final_score": 10 - i} for i in range(5)]
    )
    selected, cash_weight = select_portfolio(scored, config)
    assert len(selected) == 5
    assert cash_weight > 0


def test_turnover_calculation() -> None:
    previous_positions = {"AAPL": 0.5, "MSFT": 0.5}
    new_positions = {"AAPL": 0.4, "NVDA": 0.6}
    turnover = calculate_turnover(previous_positions, new_positions)
    assert round(turnover, 4) == 0.6


def test_market_cap_can_be_derived_from_price_and_shares() -> None:
    price_df = pd.DataFrame({"adjusted_close": [100.0, 110.0]})
    fundamentals_df = pd.DataFrame({"shares_outstanding": [1_000_000.0, 2_000_000.0]})

    result = _derive_market_cap(None, price_df, fundamentals_df)

    assert result == 220_000_000.0
