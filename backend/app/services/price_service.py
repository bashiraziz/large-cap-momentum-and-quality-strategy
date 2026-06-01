from datetime import date, datetime
import zlib

import numpy as np
import pandas as pd
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import PriceBar
from app.services.alpha_vantage_client import AlphaVantagePriceProvider
from app.services.polygon_client import PolygonPriceProvider

PRICE_SOURCE_PREFERENCE = {
    "polygon": 0,
    "alpha_vantage": 1,
    "synthetic": 2,
}


def _iter_price_sources(include_synthetic: bool = True) -> list[str]:
    return [source for source in PRICE_SOURCE_PREFERENCE if include_synthetic or source != "synthetic"]


def _seed_for_ticker(ticker: str) -> int:
    return zlib.crc32(ticker.encode("utf-8")) & 0xFFFFFFFF


def generate_synthetic_price_bars(ticker: str, start_date: date, end_date: date) -> list[dict]:
    dates = pd.bdate_range(start=start_date, end=end_date)
    if dates.empty:
        return []
    seed = _seed_for_ticker(ticker)
    rng = np.random.default_rng(seed)
    base_price = 40 + (seed % 200)
    drift = 0.0002 + (seed % 11) * 0.00003
    vol = 0.008 + (seed % 7) * 0.0015
    returns = drift + rng.normal(0, vol, len(dates))
    price_path = base_price * np.exp(np.cumsum(returns))
    volume = rng.integers(1_000_000, 12_000_000, len(dates))
    rows: list[dict] = []
    for index, ts in enumerate(dates):
        close = float(price_path[index])
        open_price = close / (1 + float(rng.normal(0, 0.01)))
        high = max(open_price, close) * (1 + float(abs(rng.normal(0, 0.01))))
        low = min(open_price, close) * (1 - float(abs(rng.normal(0, 0.01))))
        rows.append(
            {
                "date": ts.date(),
                "open": round(open_price, 4),
                "high": round(high, 4),
                "low": round(low, 4),
                "close": round(close, 4),
                "adjusted_close": round(close, 4),
                "volume": float(volume[index]),
                "vwap": round((open_price + close) / 2, 4),
            }
        )
    return rows


async def sync_price_history(
    db: Session,
    tickers: list[str],
    start_date: date,
    end_date: date,
    provider: str = "polygon",
    allow_synthetic_fallback: bool = False,
) -> dict[str, dict]:
    settings = get_settings()
    polygon_provider = PolygonPriceProvider(
        settings.polygon_api_key,
        requests_per_minute=settings.polygon_requests_per_minute,
        max_retries=settings.polygon_max_retries,
    )
    alpha_provider = AlphaVantagePriceProvider(settings.alpha_vantage_api_key)
    results: dict[str, dict] = {}

    for ticker in tickers:
        rows: list[dict] = []
        source: str | None = None
        status = "ok"
        fallback_used = False

        try:
            if provider == "synthetic":
                rows = generate_synthetic_price_bars(ticker, start_date, end_date)
                source = "synthetic"
            elif provider == "polygon":
                if not settings.polygon_api_key:
                    status = "polygon_api_key_missing"
                else:
                    rows = await polygon_provider.get_daily_bars(ticker, start_date, end_date)
                    source = "polygon" if rows else None
                if not rows and settings.alpha_vantage_api_key:
                    rows = await alpha_provider.get_daily_bars(ticker, start_date, end_date)
                    source = "alpha_vantage" if rows else source
            elif provider == "alpha_vantage":
                if not settings.alpha_vantage_api_key:
                    status = "alpha_vantage_api_key_missing"
                else:
                    rows = await alpha_provider.get_daily_bars(ticker, start_date, end_date)
                    source = "alpha_vantage" if rows else None
            else:
                status = f"unsupported_provider:{provider}"
        except Exception as exc:
            status = f"provider_error:{exc.__class__.__name__}"
            rows = []
            source = None

        if not rows and allow_synthetic_fallback:
            rows = generate_synthetic_price_bars(ticker, start_date, end_date)
            source = "synthetic"
            fallback_used = True
            status = "ok_with_synthetic_fallback"

        stored = 0
        for row in rows:
            bar_date = row["date"]
            if isinstance(bar_date, (int, float)):
                bar_date = datetime.utcfromtimestamp(bar_date / 1000).date()
            elif isinstance(bar_date, str):
                bar_date = date.fromisoformat(bar_date)

            existing = db.scalar(
                select(PriceBar).where(
                    PriceBar.ticker == ticker,
                    PriceBar.date == bar_date,
                    PriceBar.source == source,
                )
            )
            if existing is None:
                db.add(
                    PriceBar(
                        ticker=ticker,
                        date=bar_date,
                        open=float(row["open"]),
                        high=float(row["high"]),
                        low=float(row["low"]),
                        close=float(row["close"]),
                        adjusted_close=float(row.get("adjusted_close") or row["close"]),
                        volume=float(row.get("volume") or 0),
                        vwap=float(row.get("vwap") or row["close"]),
                        source=source or "unknown",
                    )
                )
                stored += 1
        db.commit()
        results[ticker] = {
            "stored": stored,
            "source": source,
            "status": status if rows or status != "ok" else "no_data_returned",
            "synthetic_fallback_used": fallback_used,
        }
    return results


def get_latest_price_source(
    db: Session,
    ticker: str,
    end_date: date | None = None,
    include_synthetic: bool = True,
) -> str | None:
    available_sources = []
    for source in _iter_price_sources(include_synthetic):
        stmt = select(PriceBar.date).where(PriceBar.ticker == ticker, PriceBar.source == source)
        if end_date is not None:
            stmt = stmt.where(PriceBar.date <= end_date)
        latest = db.scalar(stmt.order_by(desc(PriceBar.date)))
        if latest is not None:
            available_sources.append((PRICE_SOURCE_PREFERENCE[source], source, latest))
    if not available_sources:
        return None
    available_sources.sort(key=lambda item: (item[0], -item[2].toordinal()))
    return available_sources[0][1]


def get_price_frame(
    db: Session,
    ticker: str,
    start_date: date | None = None,
    end_date: date | None = None,
    source: str | None = None,
    include_synthetic: bool = True,
) -> pd.DataFrame:
    resolved_source = source or get_latest_price_source(db, ticker, end_date, include_synthetic=include_synthetic)
    if resolved_source is None:
        return pd.DataFrame()
    stmt = select(PriceBar).where(PriceBar.ticker == ticker, PriceBar.source == resolved_source)
    if start_date is not None:
        stmt = stmt.where(PriceBar.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(PriceBar.date <= end_date)
    stmt = stmt.order_by(PriceBar.date.asc())
    rows = list(db.scalars(stmt).all())
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(
        [
            {
                "date": row.date,
                "open": row.open,
                "high": row.high,
                "low": row.low,
                "close": row.close,
                "adjusted_close": row.adjusted_close or row.close,
                "volume": row.volume or 0,
                "vwap": row.vwap,
                "ticker": row.ticker,
            }
            for row in rows
        ]
    )
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def ensure_price_history(
    db: Session,
    ticker: str,
    start_date: date,
    end_date: date,
    allow_synthetic_fallback: bool = False,
) -> None:
    existing_count = db.scalar(
        select(func.count()).select_from(PriceBar).where(
            PriceBar.ticker == ticker,
            PriceBar.date >= start_date,
            PriceBar.date <= end_date,
            PriceBar.source != "synthetic",
        )
    )
    expected_days = max(0, np.busday_count(start_date, end_date) - 3)
    if (existing_count or 0) >= expected_days or not allow_synthetic_fallback:
        return
    rows = generate_synthetic_price_bars(ticker, start_date, end_date)
    for row in rows:
        existing = db.scalar(
            select(PriceBar).where(
                PriceBar.ticker == ticker,
                PriceBar.date == row["date"],
                PriceBar.source == "synthetic",
            )
        )
        if existing is None:
            db.add(
                PriceBar(
                    ticker=ticker,
                    date=row["date"],
                    open=row["open"],
                    high=row["high"],
                    low=row["low"],
                    close=row["close"],
                    adjusted_close=row["adjusted_close"],
                    volume=row["volume"],
                    vwap=row["vwap"],
                    source="synthetic",
                )
            )
    db.commit()


def get_price_health(db: Session) -> tuple[int, date | None]:
    count = db.scalar(select(func.count()).select_from(PriceBar)) or 0
    latest = db.scalar(select(func.max(PriceBar.date)))
    return int(count), latest


def get_price_source_counts(db: Session) -> dict[str, int]:
    rows = db.execute(select(PriceBar.source, func.count()).group_by(PriceBar.source)).all()
    return {str(source): int(count) for source, count in rows}
