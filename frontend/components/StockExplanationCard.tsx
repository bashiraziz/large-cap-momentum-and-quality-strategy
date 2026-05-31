import { formatDate, formatNumber } from "@/lib/formatters";
import { ExplainTickerResponse } from "@/lib/types";

type StockExplanationCardProps = {
  data: ExplainTickerResponse | null;
};

export function StockExplanationCard({ data }: StockExplanationCardProps) {
  if (!data) {
    return <div className="panel p-5 text-sm text-ink/70">No stock explanation available yet.</div>;
  }

  return (
    <div className="panel p-5">
      <p className="eyebrow">Deterministic Explanation</p>
      <h2 className="mt-2 text-2xl font-semibold">{data.ticker}</h2>
      <p className="mt-3 max-w-3xl text-sm leading-6 text-ink/80">{data.explanation}</p>
      {data.latest_score ? (
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Final</p>
            <p className="mt-2 text-lg font-semibold">{formatNumber(data.latest_score.final_score)}</p>
          </div>
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Momentum</p>
            <p className="mt-2 text-lg font-semibold">{formatNumber(data.latest_score.price_momentum_score)}</p>
          </div>
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Quality</p>
            <p className="mt-2 text-lg font-semibold">{formatNumber(data.latest_score.quality_score)}</p>
          </div>
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Trend</p>
            <p className="mt-2 text-lg font-semibold">{formatNumber(data.latest_score.trend_score)}</p>
          </div>
          <div>
            <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Last Score Date</p>
            <p className="mt-2 text-lg font-semibold">{formatDate(data.latest_score.rebalance_date)}</p>
          </div>
        </div>
      ) : null}
    </div>
  );
}

