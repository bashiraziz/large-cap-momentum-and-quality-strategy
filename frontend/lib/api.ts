import {
  BacktestRun,
  DataHealth,
  EquityCurvePoint,
  ExplainTickerResponse,
  FactorScore,
  PortfolioResponse,
  RebalanceSummary,
  StrategyConfig,
} from "./types";

function getApiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
}

export async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function safeFetchJson<T>(path: string, fallback: T, init?: RequestInit): Promise<T> {
  try {
    return await fetchJson<T>(path, init);
  } catch {
    return fallback;
  }
}

export const api = {
  currentPortfolio: () => safeFetchJson<PortfolioResponse | null>("/api/portfolio/current", null),
  rebalances: () => safeFetchJson<RebalanceSummary[]>("/api/strategy/rebalances", []),
  latestScores: () => safeFetchJson<FactorScore[]>("/api/strategy/scores/latest", []),
  tickerScores: (ticker: string) => safeFetchJson<FactorScore[]>(`/api/strategy/scores/${ticker}`, []),
  explainTicker: (ticker: string) =>
    safeFetchJson<ExplainTickerResponse | null>(`/api/explain/ticker/${ticker}`, null),
  backtestRuns: () => safeFetchJson<BacktestRun[]>("/api/backtest/runs", []),
  backtestRun: (id: number) => safeFetchJson<BacktestRun | null>(`/api/backtest/runs/${id}`, null),
  equityCurve: (id: number) =>
    safeFetchJson<EquityCurvePoint[]>(`/api/backtest/runs/${id}/equity-curve`, []),
  dataHealth: () => safeFetchJson<DataHealth | null>("/api/data/health", null),
  strategyConfigs: () => safeFetchJson<StrategyConfig[]>("/api/strategy/configs", []),
};

