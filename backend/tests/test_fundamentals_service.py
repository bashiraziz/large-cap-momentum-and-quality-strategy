from datetime import date

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base
from app.models import Fundamental
from app.services.fundamentals_service import sync_fundamentals
from app.services.sec_edgar_client import SecEdgarClient


def _session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return session_local()


def _sample_company_facts() -> dict:
    return {
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "units": {
                        "USD": [
                            {
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 900.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "start": "2024-01-01",
                                "end": "2024-12-31",
                                "val": 1000.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "NetIncomeLoss": {
                    "units": {
                        "USD": [
                            {
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 180.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "start": "2024-01-01",
                                "end": "2024-12-31",
                                "val": 220.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "EarningsPerShareDiluted": {
                    "units": {
                        "USD-per-shares": [
                            {
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 1.8,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "start": "2024-01-01",
                                "end": "2024-12-31",
                                "val": 2.2,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "NetCashProvidedByUsedInOperatingActivities": {
                    "units": {
                        "USD": [
                            {
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 260.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "start": "2024-01-01",
                                "end": "2024-12-31",
                                "val": 310.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "PaymentsToAcquirePropertyPlantAndEquipment": {
                    "units": {
                        "USD": [
                            {
                                "start": "2023-01-01",
                                "end": "2023-12-31",
                                "val": 40.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "start": "2024-01-01",
                                "end": "2024-12-31",
                                "val": 60.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "Assets": {
                    "units": {
                        "USD": [
                            {
                                "end": "2023-12-31",
                                "val": 1500.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "end": "2024-12-31",
                                "val": 1700.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
                "Liabilities": {
                    "units": {
                        "USD": [
                            {
                                "end": "2023-12-31",
                                "val": 600.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "end": "2024-12-31",
                                "val": 700.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                },
            },
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {
                                "end": "2023-12-31",
                                "val": 100.0,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-01",
                            },
                            {
                                "end": "2024-12-31",
                                "val": 102.0,
                                "fy": 2024,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2025-02-01",
                            },
                        ]
                    }
                }
            },
        }
    }


def test_sec_edgar_extracts_annual_fundamentals() -> None:
    client = SecEdgarClient("test-agent@example.com")

    rows = client.extract_fundamentals(_sample_company_facts())

    assert len(rows) == 2
    assert rows[0]["period_end_date"] == date(2023, 12, 31)
    assert rows[1]["period_end_date"] == date(2024, 12, 31)
    assert rows[1]["revenue"] == 1000.0
    assert rows[1]["net_income"] == 220.0
    assert rows[1]["eps"] == 2.2
    assert rows[1]["operating_cash_flow"] == 310.0
    assert rows[1]["capital_expenditures"] == -60.0
    assert rows[1]["free_cash_flow"] == 250.0
    assert rows[1]["shares_outstanding"] == 102.0
    assert rows[1]["total_assets"] == 1700.0
    assert rows[1]["total_liabilities"] == 700.0


class _FakeSecClient:
    async def resolve_cik(self, ticker: str) -> str | None:
        return "0000000001" if ticker == "AAPL" else None

    async def get_company_facts(self, cik: str) -> dict:
        return _sample_company_facts()

    def extract_fundamentals(self, company_facts: dict) -> list[dict]:
        return SecEdgarClient("test-agent@example.com").extract_fundamentals(company_facts)


@pytest.mark.asyncio
async def test_sync_fundamentals_persists_sec_edgar_rows() -> None:
    with _session() as session:
        result = await sync_fundamentals(session, ["AAPL"], provider="sec_edgar", sec_client=_FakeSecClient())

        assert result["AAPL"]["status"] == "ok"
        assert result["AAPL"]["source"] == "sec_edgar"
        assert result["AAPL"]["stored"] == 2
        assert session.scalar(select(func.count()).select_from(Fundamental)) == 2

        latest = session.scalar(select(Fundamental).where(Fundamental.ticker == "AAPL").order_by(Fundamental.period_end_date.desc()))
        assert latest is not None
        assert latest.source == "sec_edgar"
        assert latest.free_cash_flow == 250.0
        assert latest.total_assets == 1700.0
        assert latest.total_liabilities == 700.0
