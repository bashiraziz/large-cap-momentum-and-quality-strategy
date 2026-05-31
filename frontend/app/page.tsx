import Link from "next/link";

export default function HomePage() {
  return (
    <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr]">
      <section className="panel px-6 py-8">
        <p className="eyebrow">Transparent Rules, Visible Tradeoffs</p>
        <h1 className="mt-3 max-w-3xl font-serif text-5xl font-semibold leading-tight text-ink">
          Large-cap momentum and quality research without pretending to be a proprietary strategy.
        </h1>
        <p className="mt-6 max-w-2xl text-base leading-7 text-ink/80">
          The engine ranks large-cap names on 12-1 and 6-1 momentum, trend confirmation, cash-flow quality, and a
          modest risk penalty. It can fall back to a Treasury proxy when the model finds too few qualified stocks.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/dashboard" className="rounded-full bg-accent px-5 py-3 text-sm font-semibold text-white">
            View Dashboard
          </Link>
          <Link href="/backtest" className="rounded-full border border-border bg-panel px-5 py-3 text-sm font-semibold">
            Run Backtest
          </Link>
          <Link href="/model" className="rounded-full border border-border bg-panel px-5 py-3 text-sm font-semibold">
            View Current Model
          </Link>
        </div>
      </section>
      <section className="panel px-6 py-8">
        <p className="eyebrow">Model Rules</p>
        <ul className="mt-4 space-y-4 text-sm leading-6 text-ink/80">
          <li>Monthly rebalance on the last trading day of each month.</li>
          <li>Momentum emphasis with quality, trend, and risk as supporting inputs.</li>
          <li>Hard trend filter keeps names below the 200-day moving average out.</li>
          <li>Missing fundamentals lower confidence but do not automatically disqualify every stock.</li>
          <li>Backtests are clearly labeled as research-only and may carry survivorship bias.</li>
        </ul>
      </section>
    </div>
  );
}

