from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Ticker, UniverseMembership

STARTER_UNIVERSE_NAME = "large_cap_us"
RUSSELL_1000_SUBSET_UNIVERSE_NAME = "russell_1000_subset"

SUPPORT_TICKERS = [
    {
        "ticker": "SPY",
        "company_name": "SPDR S&P 500 ETF Trust",
        "exchange": "NYSEARCA",
        "sector": "ETF",
        "industry": "ETF",
    },
    {
        "ticker": "IWB",
        "company_name": "iShares Russell 1000 ETF",
        "exchange": "NYSEARCA",
        "sector": "ETF",
        "industry": "ETF",
    },
    {
        "ticker": "QQQ",
        "company_name": "Invesco QQQ Trust",
        "exchange": "NASDAQ",
        "sector": "ETF",
        "industry": "ETF",
    },
    {
        "ticker": "SGOV",
        "company_name": "iShares 0-3 Month Treasury Bond ETF",
        "exchange": "NYSEARCA",
        "sector": "ETF",
        "industry": "ETF",
    },
]

STARTER_UNIVERSE = [
    {"ticker": "AAPL", "company_name": "Apple", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "MSFT", "company_name": "Microsoft", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "NVDA", "company_name": "NVIDIA", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "GOOGL", "company_name": "Alphabet", "exchange": "NASDAQ", "sector": "Communication Services"},
    {"ticker": "AMZN", "company_name": "Amazon", "exchange": "NASDAQ", "sector": "Consumer Discretionary"},
    {"ticker": "META", "company_name": "Meta Platforms", "exchange": "NASDAQ", "sector": "Communication Services"},
    {"ticker": "TSLA", "company_name": "Tesla", "exchange": "NASDAQ", "sector": "Consumer Discretionary"},
    {"ticker": "AVGO", "company_name": "Broadcom", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "AMD", "company_name": "AMD", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "CRM", "company_name": "Salesforce", "exchange": "NYSE", "sector": "Information Technology"},
    {"ticker": "ORCL", "company_name": "Oracle", "exchange": "NYSE", "sector": "Information Technology"},
    {"ticker": "ADBE", "company_name": "Adobe", "exchange": "NASDAQ", "sector": "Information Technology"},
    {"ticker": "COST", "company_name": "Costco", "exchange": "NASDAQ", "sector": "Consumer Staples"},
    {"ticker": "WMT", "company_name": "Walmart", "exchange": "NYSE", "sector": "Consumer Staples"},
    {"ticker": "PG", "company_name": "Procter & Gamble", "exchange": "NYSE", "sector": "Consumer Staples"},
    {"ticker": "MA", "company_name": "Mastercard", "exchange": "NYSE", "sector": "Financials"},
    {"ticker": "V", "company_name": "Visa", "exchange": "NYSE", "sector": "Financials"},
    {"ticker": "JPM", "company_name": "JPMorgan Chase", "exchange": "NYSE", "sector": "Financials"},
    {"ticker": "LLY", "company_name": "Eli Lilly", "exchange": "NYSE", "sector": "Health Care"},
    {"ticker": "UNH", "company_name": "UnitedHealth Group", "exchange": "NYSE", "sector": "Health Care"},
    {"ticker": "XOM", "company_name": "Exxon Mobil", "exchange": "NYSE", "sector": "Energy"},
    {"ticker": "CAT", "company_name": "Caterpillar", "exchange": "NYSE", "sector": "Industrials"},
    {"ticker": "SPY", "company_name": "SPDR S&P 500 ETF Trust", "exchange": "NYSEARCA", "sector": "ETF"},
    {"ticker": "QQQ", "company_name": "Invesco QQQ Trust", "exchange": "NASDAQ", "sector": "ETF"},
]

_TICKER_NORMALIZATION_MAP = {
    "BRKB": "BRK.B",
    "BFB": "BF.B",
    "HEIA": "HEI.A",
}


def _backend_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _iwb_snapshot_path() -> Path:
    return _backend_root() / "iwb_holdings_data.json"


def _coerce_text(value: Any) -> str | None:
    text = str(value or "").strip()
    if not text or text == "-":
        return None
    return text


def _normalize_ticker(raw_ticker: str | None) -> str | None:
    ticker = _coerce_text(raw_ticker)
    if ticker is None:
        return None
    return _TICKER_NORMALIZATION_MAP.get(ticker.upper(), ticker.upper())


def _get_point_values(points: dict[str, Any], key: str, preferred_field: str = "formattedValue") -> list[Any]:
    point = points.get(key, {})
    values = point.get(preferred_field)
    if isinstance(values, list):
        return values
    values = point.get("value")
    return values if isinstance(values, list) else []


def _load_iwb_payload() -> dict[str, Any]:
    return json.loads(_iwb_snapshot_path().read_text(encoding="utf-8"))


def load_russell_1000_subset(subset_size: int | None = None) -> tuple[list[dict[str, Any]], date]:
    settings = get_settings()
    subset_size = subset_size or settings.russell_1000_subset_size
    payload = _load_iwb_payload()
    points = payload["componentsByNameMap"]["holdings"]["containersByNameMap"]["all"]["dataPointsByNameMap"]
    snapshot_values = _get_point_values(points, "dateList", preferred_field="value")
    snapshot_date = date.today()
    if snapshot_values:
        parsed = str(snapshot_values[0])
        if len(parsed) == 8 and parsed.isdigit():
            snapshot_date = date(int(parsed[0:4]), int(parsed[4:6]), int(parsed[6:8]))
        else:
            snapshot_date = date.fromisoformat(parsed)

    tickers = _get_point_values(points, "ticker")
    companies = _get_point_values(points, "issueName")
    exchanges = _get_point_values(points, "exchange")
    sectors = _get_point_values(points, "sectorName")
    asset_classes = _get_point_values(points, "assetClass")
    countries = _get_point_values(points, "countryOfRisk")
    weights = _get_point_values(points, "holdingPercent", preferred_field="value")

    rows: list[dict[str, Any]] = []
    for index, raw_ticker in enumerate(tickers):
        ticker = _normalize_ticker(raw_ticker)
        if ticker is None:
            continue
        asset_class = _coerce_text(asset_classes[index] if index < len(asset_classes) else None)
        if asset_class != "Equity":
            continue
        rows.append(
            {
                "ticker": ticker,
                "company_name": _coerce_text(companies[index] if index < len(companies) else None) or ticker,
                "exchange": _coerce_text(exchanges[index] if index < len(exchanges) else None),
                "sector": _coerce_text(sectors[index] if index < len(sectors) else None),
                "country_of_risk": _coerce_text(countries[index] if index < len(countries) else None),
                "holding_percent": float(weights[index]) if index < len(weights) and weights[index] is not None else 0.0,
            }
        )

    rows.sort(key=lambda item: item["holding_percent"], reverse=True)
    return rows[:subset_size], snapshot_date


def _seed_support_tickers(db: Session) -> None:
    for row in SUPPORT_TICKERS:
        ticker_row = db.scalar(select(Ticker).where(Ticker.ticker == row["ticker"]))
        if ticker_row is None:
            ticker_row = Ticker(ticker=row["ticker"])
            db.add(ticker_row)
        ticker_row.company_name = row["company_name"]
        ticker_row.exchange = row["exchange"]
        ticker_row.sector = row["sector"]
        ticker_row.industry = row["industry"]
        ticker_row.is_active = True


def _seed_rows(
    db: Session,
    universe_name: str,
    rows: list[dict[str, Any]],
    effective_date: date,
) -> int:
    existing = list(
        db.scalars(select(UniverseMembership).where(UniverseMembership.universe_name == universe_name)).all()
    )
    existing_map = {(row.ticker, row.effective_date): row for row in existing}
    for membership in existing:
        membership.is_active = False

    for index, row in enumerate(rows, start=1):
        ticker_row = db.scalar(select(Ticker).where(Ticker.ticker == row["ticker"]))
        if ticker_row is None:
            ticker_row = Ticker(ticker=row["ticker"])
            db.add(ticker_row)
        ticker_row.company_name = row.get("company_name") or ticker_row.company_name
        ticker_row.exchange = row.get("exchange") or ticker_row.exchange
        ticker_row.sector = row.get("sector") or ticker_row.sector
        ticker_row.is_active = True

        membership_key = (row["ticker"], effective_date)
        membership = existing_map.get(membership_key)
        if membership is None:
            membership = UniverseMembership(
                universe_name=universe_name,
                ticker=row["ticker"],
                effective_date=effective_date,
            )
            db.add(membership)

        membership.market_cap = row.get("market_cap")
        membership.rank_by_market_cap = index
        membership.sector = row.get("sector")
        membership.is_active = True

    _seed_support_tickers(db)
    db.commit()
    return len(rows)


def seed_universe(db: Session, universe_name: str | None = None) -> int:
    settings = get_settings()
    universe_name = universe_name or settings.default_universe

    if universe_name == STARTER_UNIVERSE_NAME:
        return _seed_rows(db, universe_name, STARTER_UNIVERSE, date.today())
    if universe_name == RUSSELL_1000_SUBSET_UNIVERSE_NAME:
        rows, snapshot_date = load_russell_1000_subset(settings.russell_1000_subset_size)
        return _seed_rows(db, universe_name, rows, snapshot_date)
    raise ValueError(f"Unsupported universe: {universe_name}")


def get_active_universe(db: Session, universe_name: str) -> list[UniverseMembership]:
    stmt = (
        select(UniverseMembership)
        .where(UniverseMembership.universe_name == universe_name, UniverseMembership.is_active.is_(True))
        .order_by(UniverseMembership.rank_by_market_cap.asc(), UniverseMembership.ticker.asc())
    )
    memberships = list(db.scalars(stmt).all())
    if memberships:
        return memberships
    seed_universe(db, universe_name)
    return list(db.scalars(stmt).all())


def get_universe_equity_tickers(db: Session, universe_name: str | None = None) -> list[str]:
    settings = get_settings()
    universe_name = universe_name or settings.default_universe
    return [row.ticker for row in get_active_universe(db, universe_name) if (row.sector or "").upper() != "ETF"]


def get_universe_price_sync_tickers(db: Session, universe_name: str | None = None) -> list[str]:
    tickers = set(get_universe_equity_tickers(db, universe_name))
    tickers.update(row["ticker"] for row in SUPPORT_TICKERS)
    return sorted(tickers)
