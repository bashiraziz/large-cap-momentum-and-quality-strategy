from datetime import date
import zlib

import pandas as pd
import httpx
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Fundamental
from app.services.sec_edgar_client import SecEdgarClient

FUNDAMENTALS_SOURCE_PREFERENCE = {
    "sec_edgar": 0,
    "sample": 1,
}


def _seed_for_ticker(ticker: str) -> int:
    return zlib.crc32(f"fundamental-{ticker}".encode("utf-8")) & 0xFFFFFFFF


def generate_sample_fundamentals(ticker: str, years: int = 6) -> list[dict]:
    seed = _seed_for_ticker(ticker)
    revenue = 5_000_000_000 + (seed % 9) * 2_000_000_000
    rows: list[dict] = []
    for offset in range(years, 0, -1):
        year = date.today().year - offset
        growth = 1.05 + ((seed + offset) % 7) * 0.02
        revenue *= growth
        net_margin = 0.08 + ((seed + offset) % 6) * 0.02
        fcf_margin = 0.05 + ((seed + offset) % 5) * 0.015
        net_income = revenue * net_margin
        free_cash_flow = revenue * fcf_margin
        operating_cash_flow = free_cash_flow * 1.35
        shares_outstanding = 500_000_000 + (seed % 30) * 10_000_000
        total_assets = revenue * (1.8 + ((seed + offset) % 5) * 0.15)
        total_liabilities = total_assets * (0.35 + ((seed + offset) % 4) * 0.08)
        eps = net_income / shares_outstanding
        rows.append(
            {
                "period_end_date": date(year, 12, 31),
                "fiscal_year": year,
                "fiscal_period": "FY",
                "revenue": round(revenue, 2),
                "net_income": round(net_income, 2),
                "eps": round(eps, 4),
                "operating_cash_flow": round(operating_cash_flow, 2),
                "capital_expenditures": round(-(operating_cash_flow - free_cash_flow), 2),
                "free_cash_flow": round(free_cash_flow, 2),
                "shares_outstanding": float(shares_outstanding),
                "total_assets": round(total_assets, 2),
                "total_liabilities": round(total_liabilities, 2),
            }
        )
    return rows


async def sync_fundamentals(
    db: Session,
    tickers: list[str],
    provider: str = "sec_edgar",
    allow_sample_fallback: bool = False,
    sec_client: SecEdgarClient | None = None,
) -> dict[str, dict]:
    settings = get_settings()
    sec_client = sec_client or SecEdgarClient(settings.sec_user_agent)
    stored_by_ticker: dict[str, dict] = {}
    for ticker in tickers:
        rows: list[dict] = []
        source: str | None = None
        status = "ok"
        fallback_used = False

        try:
            if provider == "sample":
                rows = generate_sample_fundamentals(ticker)
                source = "sample"
            elif provider == "sec_edgar":
                cik = await sec_client.resolve_cik(ticker)
                if cik is None:
                    status = "cik_not_found"
                else:
                    company_facts = await sec_client.get_company_facts(cik)
                    rows = sec_client.extract_fundamentals(company_facts)
                    source = "sec_edgar" if rows else None
                    status = "ok" if rows else "no_company_facts_extracted"
            else:
                status = f"unsupported_provider:{provider}"
        except httpx.HTTPStatusError as exc:
            status = f"provider_http_error:{exc.response.status_code}"
        except Exception as exc:
            status = f"provider_error:{exc.__class__.__name__}"

        if not rows and allow_sample_fallback:
            rows = generate_sample_fundamentals(ticker)
            source = "sample"
            fallback_used = True
            status = "ok_with_sample_fallback"

        stored = 0
        updated = 0
        for row in rows:
            existing = db.scalar(
                select(Fundamental).where(
                    Fundamental.ticker == ticker,
                    Fundamental.period_end_date == row["period_end_date"],
                    Fundamental.source == (source or provider),
                )
            )
            if existing is None:
                db.add(
                    Fundamental(
                        ticker=ticker,
                        period_end_date=row["period_end_date"],
                        fiscal_year=row["fiscal_year"],
                        fiscal_period=row["fiscal_period"],
                        revenue=row["revenue"],
                        net_income=row["net_income"],
                        eps=row["eps"],
                        operating_cash_flow=row["operating_cash_flow"],
                        capital_expenditures=row["capital_expenditures"],
                        free_cash_flow=row["free_cash_flow"],
                        shares_outstanding=row["shares_outstanding"],
                        total_assets=row.get("total_assets"),
                        total_liabilities=row.get("total_liabilities"),
                        source=source or provider,
                    )
                )
                stored += 1
            else:
                changed = False
                field_updates = {
                    "fiscal_year": row["fiscal_year"],
                    "fiscal_period": row["fiscal_period"],
                    "revenue": row["revenue"],
                    "net_income": row["net_income"],
                    "eps": row["eps"],
                    "operating_cash_flow": row["operating_cash_flow"],
                    "capital_expenditures": row["capital_expenditures"],
                    "free_cash_flow": row["free_cash_flow"],
                    "shares_outstanding": row["shares_outstanding"],
                    "total_assets": row.get("total_assets"),
                    "total_liabilities": row.get("total_liabilities"),
                }
                for field_name, field_value in field_updates.items():
                    if getattr(existing, field_name) != field_value:
                        setattr(existing, field_name, field_value)
                        changed = True
                if changed:
                    updated += 1
        db.commit()
        stored_by_ticker[ticker] = {
            "stored": stored,
            "updated": updated,
            "source": source,
            "status": status if rows or status != "ok" else "no_data_returned",
            "sample_fallback_used": fallback_used,
            "sample_fallback_permitted": settings.allow_sample_fundamentals_fallback,
        }
    return stored_by_ticker


def get_latest_fundamentals_source(db: Session, ticker: str, end_date: date | None = None) -> str | None:
    available_sources = []
    for source in FUNDAMENTALS_SOURCE_PREFERENCE:
        stmt = select(Fundamental.period_end_date).where(Fundamental.ticker == ticker, Fundamental.source == source)
        if end_date is not None:
            stmt = stmt.where(Fundamental.period_end_date <= end_date)
        latest = db.scalar(stmt.order_by(desc(Fundamental.period_end_date)))
        if latest is not None:
            available_sources.append((FUNDAMENTALS_SOURCE_PREFERENCE[source], source, latest))
    if not available_sources:
        return None
    available_sources.sort(key=lambda item: (item[0], -item[2].toordinal()))
    return available_sources[0][1]


def get_fundamentals_frame(db: Session, ticker: str, source: str | None = None) -> pd.DataFrame:
    resolved_source = source or get_latest_fundamentals_source(db, ticker)
    if resolved_source is None:
        return pd.DataFrame()
    stmt = (
        select(Fundamental)
        .where(Fundamental.ticker == ticker, Fundamental.source == resolved_source)
        .order_by(Fundamental.period_end_date.asc())
    )
    rows = list(db.scalars(stmt).all())
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(
        [
            {
                "period_end_date": row.period_end_date,
                "fiscal_year": row.fiscal_year,
                "fiscal_period": row.fiscal_period,
                "revenue": row.revenue,
                "net_income": row.net_income,
                "eps": row.eps,
                "operating_cash_flow": row.operating_cash_flow,
                "capital_expenditures": row.capital_expenditures,
                "free_cash_flow": row.free_cash_flow,
                "shares_outstanding": row.shares_outstanding,
                "total_assets": row.total_assets,
                "total_liabilities": row.total_liabilities,
                "ticker": row.ticker,
            }
            for row in rows
        ]
    )
    frame["period_end_date"] = pd.to_datetime(frame["period_end_date"])
    return frame


def get_fundamentals_health(db: Session) -> tuple[int, date | None]:
    count = db.scalar(select(func.count()).select_from(Fundamental)) or 0
    latest = db.scalar(select(func.max(Fundamental.period_end_date)))
    return int(count), latest


def get_fundamentals_source_counts(db: Session) -> dict[str, int]:
    rows = db.execute(select(Fundamental.source, func.count()).group_by(Fundamental.source)).all()
    return {str(source): int(count) for source, count in rows}
