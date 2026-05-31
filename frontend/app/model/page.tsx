import { FactorScoreTable } from "@/components/FactorScoreTable";
import { ModelPortfolioTable } from "@/components/ModelPortfolioTable";
import { api } from "@/lib/api";

export default async function ModelPage() {
  const [portfolio, scores] = await Promise.all([api.currentPortfolio(), api.latestScores()]);

  return (
    <div className="space-y-8">
      <section>
        <p className="eyebrow">Current Portfolio</p>
        <h1 className="mt-2 font-serif text-4xl font-semibold">Current Model Portfolio</h1>
        <p className="mt-3 max-w-3xl text-sm text-ink/75">
          Portfolio decisions are deterministic. AI is not used to pick securities; it is reserved for explanation
          layers after the rules engine has already produced a result.
        </p>
      </section>
      <div className="panel p-5 text-sm text-ink/75">
        Synthetic or sample badges mean the model is still in demonstration mode for that data stream. For useful
        momentum rankings and backtests, sync real price history first.
      </div>
      <ModelPortfolioTable positions={portfolio?.positions ?? []} />
      <section className="space-y-4">
        <h2 className="font-serif text-3xl font-semibold">Latest Factor Scores</h2>
        <FactorScoreTable scores={scores} />
      </section>
    </div>
  );
}
