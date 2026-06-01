from datetime import date

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base
from app.models import Ticker, UniverseMembership
from app.services.universe_service import (
    RUSSELL_1000_SUBSET_UNIVERSE_NAME,
    SUPPORT_TICKERS,
    get_universe_equity_tickers,
    get_universe_price_sync_tickers,
    load_russell_1000_subset,
    seed_universe,
)


def _session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return session_local()


def test_load_russell_subset_uses_official_snapshot_order() -> None:
    rows, snapshot_date = load_russell_1000_subset(10)

    assert len(rows) == 10
    assert snapshot_date == date(2026, 5, 29)
    assert [row["ticker"] for row in rows[:5]] == ["NVDA", "AAPL", "MSFT", "AMZN", "GOOGL"]


def test_seed_universe_persists_subset_and_support_tickers() -> None:
    with _session() as session:
        seeded = seed_universe(session, RUSSELL_1000_SUBSET_UNIVERSE_NAME)

        assert seeded == 250
        active_rows = list(
            session.scalars(
                select(UniverseMembership).where(
                    UniverseMembership.universe_name == RUSSELL_1000_SUBSET_UNIVERSE_NAME,
                    UniverseMembership.is_active.is_(True),
                )
            ).all()
        )
        assert len(active_rows) == 250

        for support in SUPPORT_TICKERS:
            ticker_row = session.scalar(select(Ticker).where(Ticker.ticker == support["ticker"]))
            assert ticker_row is not None
            assert ticker_row.sector == "ETF"


def test_universe_sync_helpers_include_benchmarks_only_for_price_sync() -> None:
    with _session() as session:
        seed_universe(session, RUSSELL_1000_SUBSET_UNIVERSE_NAME)

        equity_tickers = get_universe_equity_tickers(session, RUSSELL_1000_SUBSET_UNIVERSE_NAME)
        price_tickers = get_universe_price_sync_tickers(session, RUSSELL_1000_SUBSET_UNIVERSE_NAME)

        assert len(equity_tickers) == 250
        assert "SPY" not in equity_tickers
        assert "SPY" in price_tickers
        assert "IWB" in price_tickers
        assert len(price_tickers) == len(equity_tickers) + len(SUPPORT_TICKERS)
