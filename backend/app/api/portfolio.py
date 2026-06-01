from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import ModelPortfolioPosition, RebalanceRun, Ticker
from app.schemas import PositionRead
from app.services.fundamentals_service import get_latest_fundamentals_source
from app.services.price_service import get_latest_price_source

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.get("/current")
def current_portfolio(db: Session = Depends(get_db)) -> dict:
    settings = get_settings()
    run = db.scalar(select(RebalanceRun).order_by(desc(RebalanceRun.rebalance_date)))
    if run is None:
        raise HTTPException(status_code=404, detail="No portfolio available")
    rows = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.rebalance_run_id == run.id)
            .order_by(ModelPortfolioPosition.rank.asc().nullslast(), ModelPortfolioPosition.ticker.asc())
        ).all()
    )
    return {
        "rebalance_run_id": run.id,
        "rebalance_date": run.rebalance_date,
        "cash_weight": run.cash_weight,
        "turnover": run.turnover,
        "positions": [
            PositionRead(
                ticker=row.ticker,
                company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
                price_data_source=get_latest_price_source(
                    db,
                    row.ticker,
                    run.rebalance_date,
                    include_synthetic=settings.allow_synthetic_fallback,
                ),
                fundamentals_source=get_latest_fundamentals_source(db, row.ticker, run.rebalance_date),
                target_weight=row.target_weight,
                rank=row.rank,
                action=row.action,
                explanation_short=row.explanation_short,
            ).model_dump()
            for row in rows
        ],
    }


@router.get("/history")
def portfolio_history(db: Session = Depends(get_db)) -> list[dict]:
    runs = list(db.scalars(select(RebalanceRun).order_by(desc(RebalanceRun.rebalance_date))).all())
    return [
        {
            "id": run.id,
            "rebalance_date": run.rebalance_date,
            "cash_weight": run.cash_weight,
            "turnover": run.turnover,
            "status": run.status,
        }
        for run in runs
    ]


@router.get("/positions/{rebalance_run_id}")
def positions_by_rebalance(rebalance_run_id: int, db: Session = Depends(get_db)) -> list[dict]:
    settings = get_settings()
    rows = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.rebalance_run_id == rebalance_run_id)
            .order_by(ModelPortfolioPosition.rank.asc().nullslast(), ModelPortfolioPosition.ticker.asc())
        ).all()
    )
    return [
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
        ).model_dump()
        for row in rows
    ]
