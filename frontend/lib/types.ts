export type Position = {
  ticker: string;
  company_name?: string | null;
  price_data_source?: string | null;
  fundamentals_source?: string | null;
  target_weight: number;
  rank: number | null;
  action: string;
  explanation_short?: string | null;
};

export type PortfolioResponse = {
  rebalance_run_id: number;
  rebalance_date: string;
  cash_weight: number;
  turnover: number;
  positions: Position[];
};

export type FactorScore = {
  rebalance_run_id: number;
  ticker: string;
  company_name?: string | null;
  rebalance_date: string;
  price_data_source?: string | null;
  fundamentals_source?: string | null;
  mom_12_1?: number | null;
  mom_6_1?: number | null;
  mom_3m?: number | null;
  mom_1m?: number | null;
  sma_50?: number | null;
  sma_200?: number | null;
  realized_vol_126d?: number | null;
  revenue_growth_yoy?: number | null;
  eps_growth_yoy?: number | null;
  free_cash_flow_margin?: number | null;
  liabilities_to_assets?: number | null;
  price_momentum_score: number;
  quality_score: number;
  trend_score: number;
  risk_score: number;
  final_score: number;
  passed_filters: boolean;
  filter_failure_reason?: string | null;
};

export type RebalanceSummary = {
  id: number;
  rebalance_date: string;
  cash_weight: number;
  turnover: number;
  status: string;
  notes?: string | null;
};

export type BacktestRun = {
  id: number;
  strategy_config_id: number;
  start_date: string;
  end_date: string;
  initial_capital: number;
  transaction_cost_bps: number;
  slippage_bps: number;
  status: string;
  metrics_json?: Record<string, number> | null;
  created_at: string;
};

export type EquityCurvePoint = {
  date: string;
  portfolio_value: number;
  benchmark_spy_value?: number | null;
  benchmark_iwb_value?: number | null;
  benchmark_qqq_value?: number | null;
  cash_weight: number;
  drawdown: number;
};

export type ExplainTickerResponse = {
  ticker: string;
  explanation: string;
  latest_score?: FactorScore | null;
  recent_actions: Position[];
};

export type DataHealth = {
  price_bar_count: number;
  fundamentals_count: number;
  last_price_sync?: string | null;
  last_fundamentals_sync?: string | null;
  missing_fundamentals_count: number;
  price_source_counts: Record<string, number>;
  fundamentals_source_counts: Record<string, number>;
  polygon_configured: boolean;
  polygon_requests_per_minute: number;
  polygon_estimated_seconds_per_request: number;
  alpha_vantage_configured: boolean;
  sec_user_agent_configured: boolean;
  synthetic_fallback_enabled: boolean;
  sample_fallback_enabled: boolean;
  rate_limit_note: string;
  survivorship_warning: string;
};

export type StrategyConfig = {
  id: number;
  name: string;
  description?: string | null;
  target_positions: number;
  min_positions: number;
  max_positions: number;
  momentum_weight: number;
  quality_weight: number;
  trend_weight: number;
  risk_weight: number;
  max_position_weight: number;
  max_sector_weight: number;
  cash_proxy: string;
  created_at: string;
  updated_at: string;
};
