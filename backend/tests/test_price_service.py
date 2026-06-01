from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base
from app.models import PriceBar
from app.services.price_service import get_latest_price_source, get_price_frame


def _session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return session_local()


def test_get_latest_price_source_excludes_synthetic_when_requested() -> None:
    with _session() as session:
        session.add(
            PriceBar(
                ticker="COST",
                date=date(2026, 5, 30),
                open=100,
                high=101,
                low=99,
                close=100,
                adjusted_close=100,
                volume=1_000_000,
                vwap=100,
                source="synthetic",
            )
        )
        session.commit()

        assert get_latest_price_source(session, "COST") == "synthetic"
        assert get_latest_price_source(session, "COST", include_synthetic=False) is None


def test_get_price_frame_prefers_real_data_when_synthetic_is_disabled() -> None:
    with _session() as session:
        session.add_all(
            [
                PriceBar(
                    ticker="NVDA",
                    date=date(2026, 5, 29),
                    open=100,
                    high=102,
                    low=99,
                    close=101,
                    adjusted_close=101,
                    volume=1_000_000,
                    vwap=100.5,
                    source="synthetic",
                ),
                PriceBar(
                    ticker="NVDA",
                    date=date(2026, 5, 28),
                    open=98,
                    high=101,
                    low=97,
                    close=100,
                    adjusted_close=100,
                    volume=900_000,
                    vwap=99.5,
                    source="polygon",
                ),
            ]
        )
        session.commit()

        synthetic_allowed = get_price_frame(session, "NVDA")
        synthetic_disabled = get_price_frame(session, "NVDA", include_synthetic=False)

        assert len(synthetic_allowed) == 1
        assert synthetic_allowed.iloc[0]["date"].date() == date(2026, 5, 28)
        assert len(synthetic_disabled) == 1
        assert synthetic_disabled.iloc[0]["date"].date() == date(2026, 5, 28)
