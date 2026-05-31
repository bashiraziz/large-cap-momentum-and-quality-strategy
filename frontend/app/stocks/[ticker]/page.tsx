import { FactorScoreTable } from "@/components/FactorScoreTable";
import { StockExplanationCard } from "@/components/StockExplanationCard";
import { api } from "@/lib/api";

export default async function StockDetailPage({ params }: { params: Promise<{ ticker: string }> }) {
  const { ticker } = await params;
  const [explain, scores] = await Promise.all([api.explainTicker(ticker), api.tickerScores(ticker)]);

  return (
    <div className="space-y-8">
      <StockExplanationCard data={explain} />
      <section className="space-y-4">
        <h2 className="font-serif text-3xl font-semibold">Score History</h2>
        <FactorScoreTable scores={scores} />
      </section>
    </div>
  );
}

