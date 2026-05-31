import { BacktestClient } from "./BacktestClient";

import { api } from "@/lib/api";

export default async function BacktestPage() {
  const runs = await api.backtestRuns();
  const latestRun = runs[0] ?? null;
  const curve = latestRun ? await api.equityCurve(latestRun.id) : [];
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

  return (
    <div className="space-y-8">
      <section>
        <p className="eyebrow">Research-Only Backtesting</p>
        <h1 className="mt-2 font-serif text-4xl font-semibold">Backtest the Monthly Model</h1>
        <p className="mt-3 max-w-3xl text-sm leading-6 text-ink/75">
          This backtest uses the currently available universe and may have survivorship bias. Results are for research
          only.
        </p>
      </section>
      <BacktestClient initialRun={latestRun} initialCurve={curve} apiBaseUrl={apiBaseUrl} />
    </div>
  );
}

