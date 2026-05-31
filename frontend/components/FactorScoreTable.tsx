import { formatNumber, formatPercent } from "@/lib/formatters";
import { FactorScore } from "@/lib/types";
import { SourceBadge } from "./SourceBadge";

type FactorScoreTableProps = {
  scores: FactorScore[];
};

export function FactorScoreTable({ scores }: FactorScoreTableProps) {
  if (!scores.length) {
    return <div className="panel p-5 text-sm text-ink/70">No factor scores available yet.</div>;
  }

  return (
    <div className="panel overflow-hidden">
      <table className="min-w-full divide-y divide-border text-sm">
        <thead className="bg-canvas/80 text-left text-xs uppercase tracking-[0.18em] text-ink/70">
          <tr>
            <th className="px-4 py-3">Ticker</th>
            <th className="px-4 py-3">Company</th>
            <th className="px-4 py-3">Final</th>
            <th className="px-4 py-3">Momentum</th>
            <th className="px-4 py-3">Quality</th>
            <th className="px-4 py-3">Trend</th>
            <th className="px-4 py-3">Risk</th>
            <th className="px-4 py-3">12-1 Mom</th>
            <th className="px-4 py-3">FCF Margin</th>
            <th className="px-4 py-3">Data</th>
            <th className="px-4 py-3">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border bg-panel">
          {scores.map((score) => (
            <tr key={`${score.ticker}-${score.rebalance_date}`}>
              <td className="px-4 py-3 font-semibold">{score.ticker}</td>
              <td className="px-4 py-3">{score.company_name ?? "-"}</td>
              <td className="px-4 py-3">{formatNumber(score.final_score)}</td>
              <td className="px-4 py-3">{formatNumber(score.price_momentum_score)}</td>
              <td className="px-4 py-3">{formatNumber(score.quality_score)}</td>
              <td className="px-4 py-3">{formatNumber(score.trend_score)}</td>
              <td className="px-4 py-3">{formatNumber(score.risk_score)}</td>
              <td className="px-4 py-3">{formatPercent(score.mom_12_1)}</td>
              <td className="px-4 py-3">{formatPercent(score.free_cash_flow_margin)}</td>
              <td className="px-4 py-3">
                <div className="flex flex-wrap gap-2">
                  <SourceBadge source={score.price_data_source} />
                  <SourceBadge source={score.fundamentals_source} />
                </div>
              </td>
              <td className="px-4 py-3">{score.passed_filters ? "Eligible" : score.filter_failure_reason ?? "Filtered"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
