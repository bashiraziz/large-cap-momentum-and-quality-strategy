from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import BacktestEquityCurve, BacktestRun
from app.schemas import BacktestRequest, BacktestRunRead, EquityCurvePoint
from app.services.backtest_engine import run_backtest

router = APIRouter(prefix="/backtest", tags=["backtest"])


@router.post("/run", response_model=BacktestRunRead)
def run_backtest_endpoint(payload: BacktestRequest, db: Session = Depends(get_db)) -> BacktestRunRead:
    run = run_backtest(db, payload)
    return BacktestRunRead.model_validate(run)


@router.get("/runs", response_model=list[BacktestRunRead])
def list_backtest_runs(db: Session = Depends(get_db)) -> list[BacktestRunRead]:
    runs = list(db.scalars(select(BacktestRun).order_by(desc(BacktestRun.created_at))).all())
    return [BacktestRunRead.model_validate(run) for run in runs]


@router.get("/runs/{run_id}", response_model=BacktestRunRead)
def get_backtest_run(run_id: int, db: Session = Depends(get_db)) -> BacktestRunRead:
    run = db.get(BacktestRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Backtest run not found")
    return BacktestRunRead.model_validate(run)


@router.get("/runs/{run_id}/equity-curve", response_model=list[EquityCurvePoint])
def get_equity_curve(run_id: int, db: Session = Depends(get_db)) -> list[EquityCurvePoint]:
    rows = list(
        db.scalars(
            select(BacktestEquityCurve)
            .where(BacktestEquityCurve.backtest_run_id == run_id)
            .order_by(BacktestEquityCurve.date.asc())
        ).all()
    )
    return [
        EquityCurvePoint(
            date=row.date,
            portfolio_value=row.portfolio_value,
            benchmark_spy_value=row.benchmark_spy_value,
            benchmark_iwb_value=row.benchmark_iwb_value,
            benchmark_qqq_value=row.benchmark_qqq_value,
            cash_weight=row.cash_weight,
            drawdown=row.drawdown,
        )
        for row in rows
    ]

