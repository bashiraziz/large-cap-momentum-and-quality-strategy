from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import FactorScore, ModelPortfolioPosition, RebalanceRun, StrategyConfig, Ticker
from app.schemas import (
    FactorScoreRead,
    PositionRead,
    RebalanceRequest,
    RebalanceResponse,
    StrategyConfigCreate,
    StrategyConfigRead,
)
from app.services.strategy_engine import ensure_default_strategy_config, run_rebalance
from app.services.fundamentals_service import get_latest_fundamentals_source
from app.services.price_service import get_latest_price_source

router = APIRouter(prefix="/strategy", tags=["strategy"])


@router.get("/configs", response_model=list[StrategyConfigRead])
def get_configs(db: Session = Depends(get_db)) -> list[StrategyConfigRead]:
    ensure_default_strategy_config(db)
    rows = list(db.scalars(select(StrategyConfig).order_by(StrategyConfig.created_at.asc())).all())
    return [StrategyConfigRead.model_validate(row) for row in rows]


@router.post("/configs", response_model=StrategyConfigRead)
def create_config(payload: StrategyConfigCreate, db: Session = Depends(get_db)) -> StrategyConfigRead:
    config = StrategyConfig(**payload.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    return StrategyConfigRead.model_validate(config)


@router.post("/run-rebalance", response_model=RebalanceResponse)
def run_rebalance_endpoint(payload: RebalanceRequest, db: Session = Depends(get_db)) -> RebalanceResponse:
    run = run_rebalance(db, payload)
    positions = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.rebalance_run_id == run.id)
            .order_by(ModelPortfolioPosition.rank.asc().nullslast(), ModelPortfolioPosition.ticker.asc())
        ).all()
    )
    return RebalanceResponse(
        id=run.id,
        rebalance_date=run.rebalance_date,
        cash_weight=run.cash_weight,
        turnover=run.turnover,
        positions=[
            PositionRead(
                ticker=row.ticker,
                company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
                price_data_source=get_latest_price_source(db, row.ticker, run.rebalance_date),
                fundamentals_source=get_latest_fundamentals_source(db, row.ticker, run.rebalance_date),
                target_weight=row.target_weight,
                rank=row.rank,
                action=row.action,
                explanation_short=row.explanation_short,
            )
            for row in positions
        ],
    )


@router.get("/latest", response_model=RebalanceResponse)
def latest_rebalance(db: Session = Depends(get_db)) -> RebalanceResponse:
    run = db.scalar(select(RebalanceRun).order_by(RebalanceRun.rebalance_date.desc()))
    if run is None:
        raise HTTPException(status_code=404, detail="No rebalance runs found")
    positions = list(
        db.scalars(
            select(ModelPortfolioPosition)
            .where(ModelPortfolioPosition.rebalance_run_id == run.id)
            .order_by(ModelPortfolioPosition.rank.asc().nullslast(), ModelPortfolioPosition.ticker.asc())
        ).all()
    )
    return RebalanceResponse(
        id=run.id,
        rebalance_date=run.rebalance_date,
        cash_weight=run.cash_weight,
        turnover=run.turnover,
        positions=[
            PositionRead(
                ticker=row.ticker,
                company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
                price_data_source=get_latest_price_source(db, row.ticker, run.rebalance_date),
                fundamentals_source=get_latest_fundamentals_source(db, row.ticker, run.rebalance_date),
                target_weight=row.target_weight,
                rank=row.rank,
                action=row.action,
                explanation_short=row.explanation_short,
            )
            for row in positions
        ],
    )


@router.get("/rebalances")
def list_rebalances(db: Session = Depends(get_db)) -> list[dict]:
    runs = list(db.scalars(select(RebalanceRun).order_by(desc(RebalanceRun.rebalance_date))).all())
    return [
        {
            "id": run.id,
            "rebalance_date": run.rebalance_date,
            "cash_weight": run.cash_weight,
            "turnover": run.turnover,
            "status": run.status,
            "notes": run.notes,
        }
        for run in runs
    ]


@router.get("/scores/latest", response_model=list[FactorScoreRead])
def latest_scores(db: Session = Depends(get_db)) -> list[FactorScoreRead]:
    run = db.scalar(select(RebalanceRun).order_by(RebalanceRun.rebalance_date.desc()))
    if run is None:
        return []
    rows = list(
        db.scalars(
            select(FactorScore)
            .where(FactorScore.rebalance_run_id == run.id)
            .order_by(FactorScore.final_score.desc())
        ).all()
    )
    return [
        FactorScoreRead(
            ticker=row.ticker,
            company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
            rebalance_date=row.rebalance_date,
            price_data_source=get_latest_price_source(db, row.ticker, row.rebalance_date),
            fundamentals_source=get_latest_fundamentals_source(db, row.ticker, row.rebalance_date),
            mom_12_1=row.mom_12_1,
            mom_6_1=row.mom_6_1,
            mom_3m=row.mom_3m,
            mom_1m=row.mom_1m,
            sma_50=row.sma_50,
            sma_200=row.sma_200,
            realized_vol_126d=row.realized_vol_126d,
            revenue_growth_yoy=row.revenue_growth_yoy,
            eps_growth_yoy=row.eps_growth_yoy,
            free_cash_flow_margin=row.free_cash_flow_margin,
            price_momentum_score=row.price_momentum_score,
            quality_score=row.quality_score,
            trend_score=row.trend_score,
            risk_score=row.risk_score,
            final_score=row.final_score,
            passed_filters=row.passed_filters,
            filter_failure_reason=row.filter_failure_reason,
        )
        for row in rows
    ]


@router.get("/scores/{ticker}", response_model=list[FactorScoreRead])
def ticker_scores(ticker: str, db: Session = Depends(get_db)) -> list[FactorScoreRead]:
    rows = list(
        db.scalars(
            select(FactorScore).where(FactorScore.ticker == ticker.upper()).order_by(FactorScore.rebalance_date.desc())
        ).all()
    )
    return [
        FactorScoreRead(
            ticker=row.ticker,
            company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
            rebalance_date=row.rebalance_date,
            price_data_source=get_latest_price_source(db, row.ticker, row.rebalance_date),
            fundamentals_source=get_latest_fundamentals_source(db, row.ticker, row.rebalance_date),
            mom_12_1=row.mom_12_1,
            mom_6_1=row.mom_6_1,
            mom_3m=row.mom_3m,
            mom_1m=row.mom_1m,
            sma_50=row.sma_50,
            sma_200=row.sma_200,
            realized_vol_126d=row.realized_vol_126d,
            revenue_growth_yoy=row.revenue_growth_yoy,
            eps_growth_yoy=row.eps_growth_yoy,
            free_cash_flow_margin=row.free_cash_flow_margin,
            price_momentum_score=row.price_momentum_score,
            quality_score=row.quality_score,
            trend_score=row.trend_score,
            risk_score=row.risk_score,
            final_score=row.final_score,
            passed_filters=row.passed_filters,
            filter_failure_reason=row.filter_failure_reason,
        )
        for row in rows
    ]


@router.get("/scores/date/{rebalance_date}", response_model=list[FactorScoreRead])
def date_scores(rebalance_date: date, db: Session = Depends(get_db)) -> list[FactorScoreRead]:
    rows = list(
        db.scalars(
            select(FactorScore).where(FactorScore.rebalance_date == rebalance_date).order_by(FactorScore.final_score.desc())
        ).all()
    )
    return [
        FactorScoreRead(
            ticker=row.ticker,
            company_name=db.scalar(select(Ticker.company_name).where(Ticker.ticker == row.ticker)),
            rebalance_date=row.rebalance_date,
            price_data_source=get_latest_price_source(db, row.ticker, row.rebalance_date),
            fundamentals_source=get_latest_fundamentals_source(db, row.ticker, row.rebalance_date),
            mom_12_1=row.mom_12_1,
            mom_6_1=row.mom_6_1,
            mom_3m=row.mom_3m,
            mom_1m=row.mom_1m,
            sma_50=row.sma_50,
            sma_200=row.sma_200,
            realized_vol_126d=row.realized_vol_126d,
            revenue_growth_yoy=row.revenue_growth_yoy,
            eps_growth_yoy=row.eps_growth_yoy,
            free_cash_flow_margin=row.free_cash_flow_margin,
            price_momentum_score=row.price_momentum_score,
            quality_score=row.quality_score,
            trend_score=row.trend_score,
            risk_score=row.risk_score,
            final_score=row.final_score,
            passed_filters=row.passed_filters,
            filter_failure_reason=row.filter_failure_reason,
        )
        for row in rows
    ]
