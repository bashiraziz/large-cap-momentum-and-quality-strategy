import { FactorScore } from "./types";

const FILTER_REASON_LABELS: Record<string, string> = {
  market_cap_below_threshold: "Below market-cap threshold",
  low_average_dollar_volume: "Below liquidity threshold",
  missing_12_1_momentum: "Not enough price history for 12-1 momentum",
  price_below_sma_200: "Below 200-day trend filter",
  negative_free_cash_flow: "Negative free cash flow",
  negative_net_income: "Negative net income",
};

export function formatFilterStatus(score: FactorScore): string {
  if (score.passed_filters) {
    return "Eligible";
  }

  if (!score.filter_failure_reason) {
    return "Filtered out";
  }

  return score.filter_failure_reason
    .split(",")
    .map((reason) => FILTER_REASON_LABELS[reason.trim()] ?? reason.trim().replaceAll("_", " "))
    .join("; ");
}
