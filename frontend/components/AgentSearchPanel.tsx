"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

type SearchCriterion = "ticker_or_company" | "ticker" | "company";

type SearchCandidate = {
  ticker: string;
  company_name?: string | null;
};

type AgentSearchPanelProps = {
  candidates: SearchCandidate[];
  currentTicker?: string;
};

function matchesCriterion(candidate: SearchCandidate, query: string, criterion: SearchCriterion): boolean {
  const normalizedQuery = query.trim().toLowerCase();
  if (!normalizedQuery) {
    return false;
  }
  const ticker = candidate.ticker.toLowerCase();
  const company = (candidate.company_name ?? "").toLowerCase();

  if (criterion === "ticker") {
    return ticker.includes(normalizedQuery);
  }
  if (criterion === "company") {
    return company.includes(normalizedQuery);
  }
  return ticker.includes(normalizedQuery) || company.includes(normalizedQuery);
}

export function AgentSearchPanel({ candidates, currentTicker }: AgentSearchPanelProps) {
  const router = useRouter();
  const [criterion, setCriterion] = useState<SearchCriterion>("ticker_or_company");
  const [query, setQuery] = useState(currentTicker ?? "");

  const filtered = useMemo(() => {
    const unique = new Map<string, SearchCandidate>();
    for (const candidate of candidates) {
      if (!unique.has(candidate.ticker)) {
        unique.set(candidate.ticker, candidate);
      }
    }
    return Array.from(unique.values())
      .filter((candidate) => matchesCriterion(candidate, query, criterion))
      .slice(0, 8);
  }, [candidates, criterion, query]);

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const bestMatch = filtered[0];
    if (bestMatch) {
      router.push(`/stocks/${bestMatch.ticker}`);
    }
  }

  return (
    <div className="panel p-5">
      <p className="eyebrow">AI Agent Search</p>
      <h2 className="mt-2 text-2xl font-semibold">Search Criteria</h2>
      <p className="mt-3 max-w-3xl text-sm leading-6 text-ink/80">
        Search the screened universe before opening a stock explanation. The explanation remains deterministic and is
        grounded in the model&apos;s stored factor data.
      </p>
      <form className="mt-5 grid gap-3 md:grid-cols-[220px_minmax(0,1fr)]" onSubmit={handleSubmit}>
        <label className="text-sm text-ink/75">
          <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Search By</span>
          <select
            className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
            value={criterion}
            onChange={(event) => setCriterion(event.target.value as SearchCriterion)}
          >
            <option value="ticker_or_company">Ticker or Company</option>
            <option value="ticker">Ticker Only</option>
            <option value="company">Company Only</option>
          </select>
        </label>
        <label className="text-sm text-ink/75">
          <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Search Query</span>
          <input
            className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Try NVDA, NVIDIA, Apple, or Broadcom"
          />
        </label>
      </form>
      <div className="mt-5 space-y-2">
        {query.trim() ? (
          filtered.length ? (
            filtered.map((candidate) => (
              <Link
                key={candidate.ticker}
                href={`/stocks/${candidate.ticker}`}
                className="flex items-center justify-between rounded-2xl border border-border bg-canvas/80 px-4 py-3 text-sm transition hover:border-ink/25"
              >
                <div>
                  <span className="font-semibold">{candidate.ticker}</span>
                  {candidate.company_name ? <p className="text-xs text-ink/60">{candidate.company_name}</p> : null}
                </div>
                <span className="text-xs uppercase tracking-[0.16em] text-ink/50">Open</span>
              </Link>
            ))
          ) : (
            <div className="rounded-2xl border border-dashed border-border px-4 py-4 text-sm text-ink/70">
              No match found in the current screened universe. Try a ticker, a broader company name, or switch the
              search criterion.
            </div>
          )
        ) : (
          <div className="rounded-2xl border border-dashed border-border px-4 py-4 text-sm text-ink/70">
            Enter a search query to find a stock explanation.
          </div>
        )}
      </div>
    </div>
  );
}
