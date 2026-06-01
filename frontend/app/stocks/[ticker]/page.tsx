import { AgentSearchPanel } from "@/components/AgentSearchPanel";
import { FactorScoreTable } from "@/components/FactorScoreTable";
import { StockExplanationCard } from "@/components/StockExplanationCard";
import { api } from "@/lib/api";
import { isVisibleScore } from "@/lib/sourceFilters";

export default async function StockDetailPage({ params }: { params: Promise<{ ticker: string }> }) {
  const { ticker } = await params;
  const [explain, scores, latestScores] = await Promise.all([
    api.explainTicker(ticker),
    api.tickerScores(ticker),
    api.latestScores(),
  ]);
  const visibleScores = scores.filter(isVisibleScore);
  const hiddenScoreCount = scores.length - visibleScores.length;

  return (
    <div className="space-y-8">
      <AgentSearchPanel
        candidates={latestScores.map((row) => ({
          ticker: row.ticker,
          company_name: row.company_name,
        }))}
        currentTicker={ticker.toUpperCase()}
      />
      <StockExplanationCard data={explain} />
      <section className="space-y-4">
        <h2 className="font-serif text-3xl font-semibold">Score History</h2>
        {hiddenScoreCount > 0 ? (
          <div className="panel p-5 text-sm text-ink/75">
            {hiddenScoreCount} historical score row{hiddenScoreCount === 1 ? "" : "s"} hidden because no live price
            source is available for that saved run.
          </div>
        ) : null}
        <FactorScoreTable scores={visibleScores} />
      </section>
    </div>
  );
}
