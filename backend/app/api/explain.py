from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import FactorScore, ModelPortfolioPosition, Ticker
from app.schemas import ExplainTickerResponse, FactorScoreRead, PositionRead
from app.services.fundamentals_service import get_latest_fundamentals_source
from app.services.price_service import get_latest_price_source

router = APIRouter(prefix="/explain", tags=["explain"])


@router.get("/ticker/{ticker}", response_model=ExplainTickerResponse)
def explain_ticker(ticker: str, db: Session = Depends(get_db)) -> ExplainTickerResponse:
    settings = get_settings()
    ticker_upper = ticker.upper()
    latest_score_row = db.scalar(
        select(FactorScore).where(FactorScore.ticker == ticker_upper).order_by(desc(FactorScore.rebalance_date))
    )
    recent_actions = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.ticker == ticker_upper)
            .order_by(desc(ModelPortfolioPosition.created_at))
            .limit(5)
        ).all()
    )
    explanation = (
        f"{ticker_upper} is explained from deterministic factor data only. "
        f"It is never added because of an LLM opinion; it is ranked by momentum, quality, trend, and risk inputs."
    )
    latest_score = None
    if latest_score_row is not None:
        latest_price_source = get_latest_price_source(
            db,
            latest_score_row.ticker,
            latest_score_row.rebalance_date,
            include_synthetic=settings.allow_synthetic_fallback,
        )
        if latest_price_source is not None:
            latest_score = FactorScoreRead(
                ticker=latest_score_row.ticker,
                company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == latest_score_row.ticker)),
                rebalance_date=latest_score_row.rebalance_date,
                price_data_source=latest_price_source,
                fundamentals_source=get_latest_fundamentals_source(db, latest_score_row.ticker, latest_score_row.rebalance_date),
                mom_12_1=latest_score_row.mom_12_1,
                mom_6_1=latest_score_row.mom_6_1,
                mom_3m=latest_score_row.mom_3m,
                mom_1m=latest_score_row.mom_1m,
                sma_50=latest_score_row.sma_50,
                sma_200=latest_score_row.sma_200,
                realized_vol_126d=latest_score_row.realized_vol_126d,
                revenue_growth_yoy=latest_score_row.revenue_growth_yoy,
                eps_growth_yoy=latest_score_row.eps_growth_yoy,
                free_cash_flow_margin=latest_score_row.free_cash_flow_margin,
                price_momentum_score=latest_score_row.price_momentum_score,
                quality_score=latest_score_row.quality_score,
                trend_score=latest_score_row.trend_score,
                risk_score=latest_score_row.risk_score,
                final_score=latest_score_row.final_score,
                passed_filters=latest_score_row.passed_filters,
                filter_failure_reason=latest_score_row.filter_failure_reason,
            )
    return ExplainTickerResponse(
        ticker=ticker_upper,
        explanation=explanation,
        latest_score=latest_score,
        recent_actions=[
            PositionRead(
                ticker=row.ticker,
                company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
                price_data_source=get_latest_price_source(
                    db,
                    row.ticker,
                    include_synthetic=settings.allow_synthetic_fallback,
                ),
                fundamentals_source=get_latest_fundamentals_source(db, row.ticker),
                target_weight=row.target_weight,
                rank=row.rank,
                action=row.action,
                explanation_short=row.explanation_short,
            )
            for row in recent_actions
        ],
    )


@router.get("/rebalance/{rebalance_run_id}")
def explain_rebalance(rebalance_run_id: int, db: Session = Depends(get_db)) -> list[dict]:
    rows = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.rebalance_run_id == rebalance_run_id)
            .order_by(ModelPortfolioPosition.rank.asc().nullslast(), ModelPortfolioPosition.ticker.asc())
        ).all()
    )
    return [
        {
            "ticker": row.ticker,
            "action": row.action,
            "weight": row.target_weight,
            "explanation": row.explanation_short,
        }
        for row in rows
    ]
