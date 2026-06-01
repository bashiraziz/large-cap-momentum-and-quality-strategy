from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str


class SyncPricesRequest(BaseModel):
    tickers: list[str]
    start_date: date
    end_date: date
    provider: str = "polygon"
    allow_synthetic_fallback: bool = False


class SyncFundamentalsRequest(BaseModel):
    tickers: list[str]
    provider: str = "sec_edgar"
    allow_sample_fallback: bool = False


class UniverseSeedResponse(BaseModel):
    universe_name: str
    seeded_count: int


class UniverseMembershipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    universe_name: str
    ticker: str
    effective_date: date
    market_cap: float | None = None
    rank_by_market_cap: int | None = None
    sector: str | None = None
    is_active: bool


class StrategyConfigCreate(BaseModel):
    name: str
    description: str | None = None
    target_positions: int = 25
    min_positions: int = 10
    max_positions: int = 50
    momentum_weight: float = 0.60
    quality_weight: float = 0.25
    trend_weight: float = 0.10
    risk_weight: float = 0.05
    max_position_weight: float = 0.05
    max_sector_weight: float = 0.30
    cash_proxy: str = "SGOV"


class StrategyConfigRead(StrategyConfigCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class RebalanceRequest(BaseModel):
    config_id: int | None = None
    rebalance_date: date
    universe_name: str = "russell_1000_subset"


class PositionRead(BaseModel):
    ticker: str
    company_name: str | None = None
    price_data_source: str | None = None
    fundamentals_source: str | None = None
    target_weight: float
    rank: int | None = None
    action: str
    explanation_short: str | None = None


class RebalanceResponse(BaseModel):
    id: int
    rebalance_date: date
    cash_weight: float
    turnover: float
    positions: list[PositionRead]


class FactorScoreRead(BaseModel):
    rebalance_run_id: int
    ticker: str
    company_name: str | None = None
    rebalance_date: date
    price_data_source: str | None = None
    fundamentals_source: str | None = None
    mom_12_1: float | None = None
    mom_6_1: float | None = None
    mom_3m: float | None = None
    mom_1m: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    realized_vol_126d: float | None = None
    revenue_growth_yoy: float | None = None
    eps_growth_yoy: float | None = None
    free_cash_flow_margin: float | None = None
    liabilities_to_assets: float | None = None
    price_momentum_score: float
    quality_score: float
    trend_score: float
    risk_score: float
    final_score: float
    passed_filters: bool
    filter_failure_reason: str | None = None


class BacktestRequest(BaseModel):
    config_id: int | None = None
    universe_name: str = "russell_1000_subset"
    start_date: date
    end_date: date
    initial_capital: float = 100_000
    target_positions: int | None = None
    cash_proxy: str | None = None
    transaction_cost_bps: float = 5.0
    slippage_bps: float = 5.0
    use_sector_constraints: bool = False
    use_quality_filter: bool = True


class BacktestRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_config_id: int
    start_date: date
    end_date: date
    initial_capital: float
    transaction_cost_bps: float
    slippage_bps: float
    status: str
    metrics_json: dict[str, Any] | None = None
    created_at: datetime


class EquityCurvePoint(BaseModel):
    date: date
    portfolio_value: float
    benchmark_spy_value: float | None = None
    benchmark_iwb_value: float | None = None
    benchmark_qqq_value: float | None = None
    cash_weight: float
    drawdown: float


class ExplainTickerResponse(BaseModel):
    ticker: str
    explanation: str
    latest_score: FactorScoreRead | None = None
    recent_actions: list[PositionRead] = Field(default_factory=list)


class DataHealthResponse(BaseModel):
    price_bar_count: int
    fundamentals_count: int
    last_price_sync: date | None = None
    last_fundamentals_sync: date | None = None
    missing_fundamentals_count: int
    price_source_counts: dict[str, int]
    fundamentals_source_counts: dict[str, int]
    polygon_configured: bool
    polygon_requests_per_minute: int
    polygon_estimated_seconds_per_request: float
    alpha_vantage_configured: bool
    sec_user_agent_configured: bool
    synthetic_fallback_enabled: bool
    sample_fallback_enabled: bool
    rate_limit_note: str
    survivorship_warning: str
