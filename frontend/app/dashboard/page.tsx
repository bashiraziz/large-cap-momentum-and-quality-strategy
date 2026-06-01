import { AgentSearchPanel } from "@/components/AgentSearchPanel";
import { BacktestChart } from "@/components/BacktestChart";
import { MetricCard } from "@/components/MetricCard";
import { ModelPortfolioTable } from "@/components/ModelPortfolioTable";
import { RebalanceHistoryTable } from "@/components/RebalanceHistoryTable";
import { SourceBadge } from "@/components/SourceBadge";
import { api } from "@/lib/api";
import { formatDate, formatNumber, formatPercent } from "@/lib/formatters";
import { isVisiblePosition, isVisibleScore } from "@/lib/sourceFilters";

export default async function DashboardPage() {
  const [portfolio, rebalances, scores, runs] = await Promise.all([
    api.currentPortfolio(),
    api.rebalances(),
    api.latestScores(),
    api.backtestRuns(),
  ]);
  const latestRun = runs[0] ?? null;
  const equityCurve = latestRun ? await api.equityCurve(latestRun.id) : [];
  const visiblePositions = (portfolio?.positions ?? []).filter(isVisiblePosition);
  const livePositions = visiblePositions.filter((row) => row.action !== "REMOVE" && row.action !== "CASH");
  const additions = visiblePositions.filter((row) => row.action === "ADD").slice(0, 6);
  const visibleScores = scores.filter(isVisibleScore);
  const hiddenPositionCount = (portfolio?.positions ?? []).length - visiblePositions.length;
  const averageMomentum =
    visibleScores.length > 0
      ? visibleScores.reduce((sum, row) => sum + row.price_momentum_score, 0) / visibleScores.length
      : 0;
  const averageQuality =
    visibleScores.length > 0 ? visibleScores.reduce((sum, row) => sum + row.quality_score, 0) / visibleScores.length : 0;

  return (
    <div className="space-y-8">
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Current Holdings Count" value={String(livePositions.length)} />
        <MetricCard
          label="Cash / Total Assets"
          value={formatPercent(portfolio?.cash_weight ?? 0)}
          detail="Share of the model portfolio currently allocated to the cash or Treasury proxy."
        />
        <MetricCard label="Last Rebalance Date" value={formatDate(portfolio?.rebalance_date)} />
        <MetricCard label="Average Momentum Score" value={formatNumber(averageMomentum)} />
        <MetricCard label="Average Quality Score" value={formatNumber(averageQuality)} />
        <MetricCard
          label="YTD Model Return"
          value={formatPercent((latestRun?.metrics_json?.total_return as number | undefined) ?? 0)}
        />
        <MetricCard
          label="Model CAGR"
          value={formatPercent((latestRun?.metrics_json?.CAGR as number | undefined) ?? 0)}
        />
        <MetricCard label="Benchmark Context" value="SPY / IWB / QQQ" detail="Displayed on the equity curve when backtest data exists." />
      </section>

      <div className="panel p-5 text-sm text-ink/75">
        <p className="font-semibold">Data provenance matters here.</p>
        <p className="mt-2">
          Price momentum and backtest results are only useful when the price source is live market data such as
          Polygon or Alpha Vantage. Sample badges indicate demo fundamentals. Synthetic-priced rows are hidden when
          fallback is disabled.
        </p>
      </div>
      {hiddenPositionCount > 0 ? (
        <div className="panel p-5 text-sm text-ink/75">
          {hiddenPositionCount} saved portfolio row{hiddenPositionCount === 1 ? "" : "s"} hidden because they do not
          have a live price source yet. Run live sync, then rerun the rebalance.
        </div>
      ) : null}

      <AgentSearchPanel
        candidates={visibleScores.map((row) => ({
          ticker: row.ticker,
          company_name: row.company_name,
        }))}
      />

      <section className="grid gap-8 xl:grid-cols-[1.3fr_0.7fr]">
        <BacktestChart points={equityCurve} />
        <div className="panel p-5">
          <p className="eyebrow">Recent Additions</p>
          <div className="mt-4 space-y-3 text-sm">
            {additions.length ? additions.map((row) => (
              <div key={row.ticker} className="rounded-2xl border border-border bg-canvas/80 px-4 py-3">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="font-semibold">{row.ticker}</span>
                    {row.company_name ? <p className="text-xs text-ink/60">{row.company_name}</p> : null}
                    <div className="mt-2 flex flex-wrap gap-2">
                      <SourceBadge source={row.price_data_source} />
                      <SourceBadge source={row.fundamentals_source} />
                    </div>
                  </div>
                  <span>{formatPercent(row.target_weight)}</span>
                </div>
                <p className="mt-2 text-ink/70">{row.explanation_short}</p>
              </div>
            )) : <p className="text-ink/70">No additions recorded yet.</p>}
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="font-serif text-3xl font-semibold">Current Model</h2>
          <p className="text-sm text-ink/65">Top holdings, recent actions, and deterministic rationale.</p>
        </div>
        <ModelPortfolioTable positions={visiblePositions} />
      </section>

      <section className="space-y-4">
        <h2 className="font-serif text-3xl font-semibold">Rebalance History</h2>
        <RebalanceHistoryTable rows={rebalances} />
      </section>
    </div>
  );
}
