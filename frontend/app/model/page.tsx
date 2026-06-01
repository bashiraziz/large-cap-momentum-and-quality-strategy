import { FactorScoreTable } from "@/components/FactorScoreTable";
import { ModelPortfolioTable } from "@/components/ModelPortfolioTable";
import { TableColumnGuide } from "@/components/TableColumnGuide";
import { api } from "@/lib/api";
import { formatPercent } from "@/lib/formatters";
import { isVisiblePosition, isVisibleScore } from "@/lib/sourceFilters";

export default async function ModelPage() {
  const [portfolio, scores] = await Promise.all([api.currentPortfolio(), api.latestScores()]);
  const visiblePositions = (portfolio?.positions ?? []).filter(isVisiblePosition);
  const visibleScores = scores.filter(isVisibleScore);
  const hiddenPositionCount = (portfolio?.positions ?? []).length - visiblePositions.length;
  const hiddenScoreCount = scores.length - visibleScores.length;
  const screenedUniverseCount = scores.length;
  const currentModelGuide = [
    {
      column: "Rank",
      computation: "Set after eligible names are sorted by final score, highest first.",
      purpose: "Shows the order of the selected holdings inside the finished model portfolio.",
      meaning: "A lower number means the stock ranked more strongly in the latest rebalance.",
    },
    {
      column: "Ticker",
      computation: "Pulled from the stored security symbol.",
      purpose: "Identifies the exact traded security.",
      meaning: "Tells the user which stock or ETF the row refers to.",
    },
    {
      column: "Company",
      computation: "Pulled from the ticker master record.",
      purpose: "Provides the human-readable business name behind the symbol.",
      meaning: "Lets the user recognize the company without decoding the ticker.",
    },
    {
      column: "Weight",
      computation:
        "Calculated in the portfolio selection step. The current strategy uses equal-weight sizing capped by max position weight, so 25 holdings become roughly 4.0% each.",
      purpose: "Shows the target portfolio allocation for that name.",
      meaning: "Tells the user how much of the model portfolio belongs in the stock.",
    },
    {
      column: "Action",
      computation: "Derived by comparing the latest portfolio with the previous rebalance: ADD, KEEP, REMOVE, or CASH.",
      purpose: "Shows what changed in the latest rebalance.",
      meaning: "Tells the user whether the stock entered, stayed, exited, or whether residual capital went to cash.",
    },
    {
      column: "Data",
      computation: "Resolved from the latest available stored price source and fundamentals source for that ticker.",
      purpose: "Makes data provenance explicit instead of hiding it.",
      meaning: "Tells the user whether the row is backed by live prices, SEC filings, fallback data, or missing inputs.",
    },
    {
      column: "Reason",
      computation: "Built from the row's factor results and action in the explanation service.",
      purpose: "Summarizes the decision drivers in plain English.",
      meaning: "Tells the user why the model added, kept, or removed the stock.",
    },
  ];
  const factorScoreGuide = [
    {
      column: "Ticker / Company",
      computation: "Pulled from the stored security master and latest scored universe row.",
      purpose: "Identifies the stock being evaluated.",
      meaning: "Tells the user which company the factor row belongs to.",
    },
    {
      column: "Final",
      computation:
        "Weighted sum of component scores: 0.60 momentum + 0.25 quality + 0.10 trend + 0.05 risk.",
      purpose: "Produces the single ranking number used to sort the universe.",
      meaning: "Tells the user the stock's overall model strength versus peers.",
    },
    {
      column: "Momentum",
      computation:
        "Composite z-score from 12-1 momentum, 6-1 momentum, and 3-month momentum using 50% / 30% / 20% weights.",
      purpose: "Captures medium-term price leadership.",
      meaning: "Tells the user whether the stock has strong relative price momentum.",
    },
    {
      column: "Quality",
      computation:
        "Composite score from revenue growth, EPS growth, free-cash-flow margin, and positive FCF / net income checks.",
      purpose: "Measures the strength of the company's fundamentals.",
      meaning: "Tells the user whether the business quality helps or hurts the stock's rank.",
    },
    {
      column: "Trend",
      computation:
        "Based on whether price is above the 200-day moving average and whether the 50-day moving average is above the 200-day moving average.",
      purpose: "Confirms that momentum is supported by a healthy trend structure.",
      meaning: "Tells the user whether the stock's price trend is technically supportive.",
    },
    {
      column: "Risk",
      computation: "Negative z-score of 126-day realized volatility, so lower volatility scores better.",
      purpose: "Applies a modest penalty to more volatile stocks.",
      meaning: "Tells the user whether risk characteristics are improving or dragging the rank.",
    },
    {
      column: "12-1 Mom",
      computation: "Price 21 trading days ago divided by price 252 trading days ago, minus 1.",
      purpose: "Shows the classic momentum signal that ignores the most recent month.",
      meaning: "Tells the user the stock's raw long-horizon momentum before scoring.",
    },
    {
      column: "FCF Margin",
      computation: "Free cash flow divided by revenue from the latest available fundamentals period.",
      purpose: "Measures how efficiently the business converts revenue into cash.",
      meaning: "Tells the user whether the company is generating healthy free cash flow economics.",
    },
    {
      column: "Liab / Assets",
      computation: "Total liabilities divided by total assets from the latest available SEC annual balance-sheet filing.",
      purpose: "Shows balance-sheet leverage in a simple ratio.",
      meaning: "Tells the user what share of the asset base is financed by liabilities. Higher percentages generally mean more leverage.",
    },
    {
      column: "Data",
      computation: "Resolved from the latest stored price source and fundamentals source used for that row.",
      purpose: "Shows where each input came from.",
      meaning: "Tells the user how complete and trustworthy the underlying inputs are.",
    },
    {
      column: "Status",
      computation:
        "Set by the filter rules: market cap threshold, average dollar volume threshold, momentum availability, 200-day trend, and positive FCF / net income when fundamentals are complete.",
      purpose: "Separates scored names from actually eligible names.",
      meaning: "Tells the user whether the stock passed the selection rules or why it failed.",
    },
  ];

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
        Sample badges still mean the fundamentals stream is in demo mode. Synthetic-priced rows are hidden here when
        fallback is disabled.
      </div>
      {hiddenPositionCount > 0 ? (
        <div className="panel p-5 text-sm text-ink/75">
          {hiddenPositionCount} portfolio row{hiddenPositionCount === 1 ? "" : "s"} hidden because no live price
          source is available yet. Run live sync, then rerun the rebalance.
        </div>
      ) : null}
      <div className="panel p-5 text-sm text-ink/75">
        {visiblePositions.length} holding{visiblePositions.length === 1 ? "" : "s"} selected from a{" "}
        {screenedUniverseCount}-stock screened universe in the latest rebalance.
      </div>
      <div className="panel p-5 text-sm text-ink/75">
        Cash allocation in the latest rebalance: {formatPercent(portfolio?.cash_weight ?? 0)} of total portfolio
        assets.
      </div>
      <TableColumnGuide
        title="How To Read The Current Model Table"
        intro="This table answers a portfolio question: what does the model currently hold, how much weight is assigned to each name, what changed in the last rebalance, and why."
        entries={currentModelGuide}
      />
      <ModelPortfolioTable positions={visiblePositions} />
      <section className="space-y-4">
        <h2 className="font-serif text-3xl font-semibold">Latest Factor Scores</h2>
        {hiddenScoreCount > 0 ? (
          <div className="panel p-5 text-sm text-ink/75">
            {hiddenScoreCount} score row{hiddenScoreCount === 1 ? "" : "s"} hidden because they only have synthetic
            price history in the latest saved run.
          </div>
        ) : null}
        <TableColumnGuide
          title="How To Read The Latest Factor Scores Table"
          intro="This table answers a ranking question: how each screened stock was scored before the portfolio was selected, which raw inputs drove that score, and whether the stock passed the model's eligibility filters."
          entries={factorScoreGuide}
        />
        <FactorScoreTable scores={visibleScores} />
      </section>
    </div>
  );
}
