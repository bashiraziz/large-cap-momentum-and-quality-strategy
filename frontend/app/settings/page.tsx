import { api } from "@/lib/api";
import { formatPercent } from "@/lib/formatters";

export default async function SettingsPage() {
  const configs = await api.strategyConfigs();
  const config = configs[0] ?? null;

  return (
    <div className="space-y-8">
      <section>
        <p className="eyebrow">Read-Only Configuration</p>
        <h1 className="mt-2 font-serif text-4xl font-semibold">Strategy Settings</h1>
        <p className="mt-3 max-w-3xl text-sm text-ink/75">
          The database schema supports multiple strategy configurations. This page exposes the default configuration
          used by the current deterministic engine.
        </p>
      </section>
      <div className="panel grid gap-4 p-5 md:grid-cols-2 xl:grid-cols-4">
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Target Positions</p>
          <p className="mt-2 text-xl font-semibold">{config?.target_positions ?? "N/A"}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Momentum Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.momentum_weight)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Quality Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.quality_weight)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Trend Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.trend_weight)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Risk Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.risk_weight)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Cash Proxy</p>
          <p className="mt-2 text-xl font-semibold">{config?.cash_proxy ?? "N/A"}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Max Position Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.max_position_weight)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-ink/55">Max Sector Weight</p>
          <p className="mt-2 text-xl font-semibold">{formatPercent(config?.max_sector_weight)}</p>
        </div>
      </div>
    </div>
  );
}
