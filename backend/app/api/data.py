from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import Fundamental, Ticker, UniverseMembership
from app.schemas import DataHealthResponse, SyncFundamentalsRequest, SyncPricesRequest
from app.services.fundamentals_service import (
    get_fundamentals_health,
    get_fundamentals_source_counts,
    sync_fundamentals,
)
from app.services.price_service import get_price_health, get_price_source_counts, sync_price_history

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/sync-prices")
async def sync_prices(request: SyncPricesRequest, db: Session = Depends(get_db)) -> dict:
    stored = await sync_price_history(
        db,
        request.tickers,
        request.start_date,
        request.end_date,
        request.provider,
        request.allow_synthetic_fallback,
    )
    return {"status": "ok", "stored": stored}


@router.post("/sync-fundamentals")
async def sync_fundamentals_endpoint(request: SyncFundamentalsRequest, db: Session = Depends(get_db)) -> dict:
    stored = await sync_fundamentals(db, request.tickers, request.provider, request.allow_sample_fallback)
    return {"status": "ok", "stored": stored}


@router.get("/health", response_model=DataHealthResponse)
def data_health(db: Session = Depends(get_db)) -> DataHealthResponse:
    settings = get_settings()
    price_bar_count, last_price_sync = get_price_health(db)
    fundamentals_count, last_fundamentals_sync = get_fundamentals_health(db)
    price_source_counts = get_price_source_counts(db)
    fundamentals_source_counts = get_fundamentals_source_counts(db)
    missing_fundamentals_count = (
        db.scalar(
            select(func.count())
            .select_from(Ticker)
            .where(
                Ticker.ticker.not_in(
                    select(Fundamental.ticker).distinct()
                ),
                Ticker.ticker.in_(select(UniverseMembership.ticker).where(UniverseMembership.is_active.is_(True))),
            )
        )
        or 0
    )
    return DataHealthResponse(
        price_bar_count=price_bar_count,
        fundamentals_count=fundamentals_count,
        last_price_sync=last_price_sync,
        last_fundamentals_sync=last_fundamentals_sync,
        missing_fundamentals_count=int(missing_fundamentals_count),
        price_source_counts=price_source_counts,
        fundamentals_source_counts=fundamentals_source_counts,
        polygon_configured=bool(settings.polygon_api_key),
        polygon_requests_per_minute=settings.polygon_requests_per_minute,
        polygon_estimated_seconds_per_request=round(60 / settings.polygon_requests_per_minute, 2),
        alpha_vantage_configured=bool(settings.alpha_vantage_api_key),
        sec_user_agent_configured=bool(settings.sec_user_agent),
        synthetic_fallback_enabled=settings.allow_synthetic_fallback,
        sample_fallback_enabled=settings.allow_sample_fundamentals_fallback,
        rate_limit_note=(
            f"Polygon sync pacing is configured for {settings.polygon_requests_per_minute} requests per minute, "
            f"or about one request every {round(60 / settings.polygon_requests_per_minute, 2)} seconds."
        ),
        survivorship_warning="This backtest uses the currently available universe and may have survivorship bias. Results are for research only.",
    )
