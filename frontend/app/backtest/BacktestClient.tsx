"use client";

import { useState } from "react";

import { BacktestChart } from "@/components/BacktestChart";
import { formatNumber, formatPercent } from "@/lib/formatters";
import { BacktestRun, EquityCurvePoint } from "@/lib/types";

type BacktestClientProps = {
  initialRun: BacktestRun | null;
  initialCurve: EquityCurvePoint[];
  apiBaseUrl: string;
};

export function BacktestClient({ initialRun, initialCurve, apiBaseUrl }: BacktestClientProps) {
  const [run, setRun] = useState<BacktestRun | null>(initialRun);
  const [curve, setCurve] = useState<EquityCurvePoint[]>(initialCurve);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    const form = new FormData(event.currentTarget);
    const payload = {
      start_date: form.get("start_date"),
      end_date: form.get("end_date"),
      initial_capital: Number(form.get("initial_capital")),
      target_positions: Number(form.get("target_positions")),
      transaction_cost_bps: Number(form.get("transaction_cost_bps")),
      slippage_bps: Number(form.get("slippage_bps")),
      cash_proxy: String(form.get("cash_proxy")),
      use_sector_constraints: false,
      use_quality_filter: true,
    };

    try {
      const runResponse = await fetch(`${apiBaseUrl}/api/backtest/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!runResponse.ok) {
        throw new Error(`Backtest failed with status ${runResponse.status}`);
      }
      const newRun = (await runResponse.json()) as BacktestRun;
      const curveResponse = await fetch(`${apiBaseUrl}/api/backtest/runs/${newRun.id}/equity-curve`);
      const newCurve = (await curveResponse.json()) as EquityCurvePoint[];
      setRun(newRun);
      setCurve(newCurve);
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : "Backtest failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <form onSubmit={handleSubmit} className="panel grid gap-4 p-5 md:grid-cols-2 xl:grid-cols-3">
        <label className="text-sm">
          <span className="mb-2 block font-medium">Start date</span>
          <input name="start_date" type="date" defaultValue="2021-01-01" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm">
          <span className="mb-2 block font-medium">End date</span>
          <input name="end_date" type="date" defaultValue="2025-12-31" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm">
          <span className="mb-2 block font-medium">Initial capital</span>
          <input name="initial_capital" type="number" defaultValue="100000" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm">
          <span className="mb-2 block font-medium">Target positions</span>
          <input name="target_positions" type="number" defaultValue="25" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm">
          <span className="mb-2 block font-medium">Transaction cost bps</span>
          <input name="transaction_cost_bps" type="number" defaultValue="5" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm">
          <span className="mb-2 block font-medium">Slippage bps</span>
          <input name="slippage_bps" type="number" defaultValue="5" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <label className="text-sm md:col-span-2 xl:col-span-1">
          <span className="mb-2 block font-medium">Cash proxy</span>
          <input name="cash_proxy" type="text" defaultValue="SGOV" className="w-full rounded-2xl border border-border bg-canvas px-4 py-3" />
        </label>
        <div className="flex items-end">
          <button type="submit" disabled={loading} className="rounded-full bg-accent px-5 py-3 text-sm font-semibold text-white disabled:opacity-60">
            {loading ? "Running..." : "Run Backtest"}
          </button>
        </div>
      </form>

      {error ? <div className="panel border-warn bg-warnSoft p-4 text-sm text-warn">{error}</div> : null}

      <BacktestChart points={curve} />

      {run?.metrics_json ? (
        <div className="panel p-5">
          <p className="eyebrow">Metrics</p>
          <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <div>
              <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Total Return</p>
              <p className="mt-2 text-xl font-semibold">{formatPercent(run.metrics_json.total_return as number)}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.16em] text-ink/55">CAGR</p>
              <p className="mt-2 text-xl font-semibold">{formatPercent(run.metrics_json.CAGR as number)}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Sharpe</p>
              <p className="mt-2 text-xl font-semibold">{formatNumber(run.metrics_json.Sharpe_ratio as number)}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Max Drawdown</p>
              <p className="mt-2 text-xl font-semibold">{formatPercent(run.metrics_json.max_drawdown as number)}</p>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

