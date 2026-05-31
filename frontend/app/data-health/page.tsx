import { MetricCard } from "@/components/MetricCard";
import { SourceBadge } from "@/components/SourceBadge";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/formatters";

export default async function DataHealthPage() {
  const dataHealth = await api.dataHealth();

  return (
    <div className="space-y-8">
      <section>
        <p className="eyebrow">Provider Status</p>
        <h1 className="mt-2 font-serif text-4xl font-semibold">Data Health</h1>
        <p className="mt-3 max-w-3xl text-sm text-ink/75">
          API key status is shown without exposing secrets. The app should prefer live market data and only use
          synthetic or sample data when you explicitly ask it to.
        </p>
      </section>
      <div className="panel border-accent bg-accentSoft p-5 text-sm text-ink/80">
        <p className="font-semibold">Live price sync time depends on the configured Polygon rate limit.</p>
        <p className="mt-2">
          {dataHealth?.rate_limit_note ?? "Polygon rate-limit pacing is not available."}
        </p>
      </div>
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <MetricCard label="Price Bars" value={String(dataHealth?.price_bar_count ?? 0)} />
        <MetricCard label="Fundamentals Rows" value={String(dataHealth?.fundamentals_count ?? 0)} />
        <MetricCard label="Missing Fundamentals" value={String(dataHealth?.missing_fundamentals_count ?? 0)} />
        <MetricCard label="Last Price Sync" value={formatDate(dataHealth?.last_price_sync)} />
        <MetricCard label="Last Fundamentals Sync" value={formatDate(dataHealth?.last_fundamentals_sync)} />
        <MetricCard
          label="Configured Providers"
          value={[
            dataHealth?.polygon_configured ? "Polygon" : null,
            dataHealth?.alpha_vantage_configured ? "Alpha Vantage" : null,
            dataHealth?.sec_user_agent_configured ? "SEC EDGAR" : null,
          ]
            .filter(Boolean)
            .join(", ") || "No Live Providers Configured"}
        />
        <MetricCard
          label="Polygon RPM"
          value={String(dataHealth?.polygon_requests_per_minute ?? 0)}
          detail={`About one request every ${dataHealth?.polygon_estimated_seconds_per_request ?? 0} seconds.`}
        />
      </section>
      <div className="panel p-5">
        <p className="eyebrow">Stored Sources</p>
        <div className="mt-4 grid gap-6 lg:grid-cols-2">
          <div>
            <p className="text-sm font-semibold text-ink">Price Sources</p>
            <div className="mt-3 flex flex-wrap gap-3">
              {Object.entries(dataHealth?.price_source_counts ?? {}).map(([source, count]) => (
                <div key={source} className="flex items-center gap-2">
                  <SourceBadge source={source} />
                  <span className="text-sm text-ink/70">{count}</span>
                </div>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-semibold text-ink">Fundamentals Sources</p>
            <div className="mt-3 flex flex-wrap gap-3">
              {Object.entries(dataHealth?.fundamentals_source_counts ?? {}).map(([source, count]) => (
                <div key={source} className="flex items-center gap-2">
                  <SourceBadge source={source} />
                  <span className="text-sm text-ink/70">{count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <div className="panel p-5 text-sm text-ink/75">
        <p>
          Synthetic fallback enabled: <span className="font-semibold">{String(dataHealth?.synthetic_fallback_enabled ?? false)}</span>
        </p>
        <p className="mt-2">
          Sample fundamentals fallback enabled: <span className="font-semibold">{String(dataHealth?.sample_fallback_enabled ?? false)}</span>
        </p>
      </div>
      <div className="panel p-5 text-sm text-ink/75">{dataHealth?.survivorship_warning}</div>
    </div>
  );
}
