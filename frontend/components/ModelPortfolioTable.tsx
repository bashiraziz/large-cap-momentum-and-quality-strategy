"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import { formatPercent } from "@/lib/formatters";
import { actionDisplay, actionTooltip } from "@/lib/portfolioDisplay";
import { Position } from "@/lib/types";
import { InfoTooltip } from "./InfoTooltip";
import { SourceBadge } from "./SourceBadge";

type ModelPortfolioTableProps = {
  positions: Position[];
};

type ModelSortKey = "rank" | "ticker" | "company" | "weight" | "action" | "data";
type SortDirection = "asc" | "desc";

const stickyHeaderClass = "sticky top-0 z-20 bg-canvas/95 px-4 py-3 backdrop-blur";

function compareText(left: string | null | undefined, right: string | null | undefined) {
  return (left ?? "").localeCompare(right ?? "");
}

export function ModelPortfolioTable({ positions }: ModelPortfolioTableProps) {
  const [query, setQuery] = useState("");
  const [actionFilter, setActionFilter] = useState("all");
  const [priceSourceFilter, setPriceSourceFilter] = useState("all");
  const [fundamentalsSourceFilter, setFundamentalsSourceFilter] = useState("all");
  const [sortKey, setSortKey] = useState<ModelSortKey>("rank");
  const [sortDirection, setSortDirection] = useState<SortDirection>("asc");

  const availableActionOptions = useMemo(
    () => ["all", ...Array.from(new Set(positions.map((position) => position.action))).sort()],
    [positions],
  );
  const availablePriceSourceOptions = useMemo(
    () =>
      ["all", ...Array.from(new Set(positions.map((position) => position.price_data_source ?? "missing"))).sort()],
    [positions],
  );
  const availableFundamentalsSourceOptions = useMemo(
    () =>
      [
        "all",
        ...Array.from(new Set(positions.map((position) => position.fundamentals_source ?? "missing"))).sort(),
      ],
    [positions],
  );

  const filteredPositions = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    const matched = positions.filter((position) => {
      const ticker = position.ticker.toLowerCase();
      const company = (position.company_name ?? "").toLowerCase();
      const queryMatch = !normalizedQuery || ticker.includes(normalizedQuery) || company.includes(normalizedQuery);
      const actionMatch = actionFilter === "all" || position.action === actionFilter;
      const priceSource = position.price_data_source ?? "missing";
      const priceMatch = priceSourceFilter === "all" || priceSource === priceSourceFilter;
      const fundamentalsSource = position.fundamentals_source ?? "missing";
      const fundamentalsMatch =
        fundamentalsSourceFilter === "all" || fundamentalsSource === fundamentalsSourceFilter;
      return queryMatch && actionMatch && priceMatch && fundamentalsMatch;
    });

    return [...matched].sort((left, right) => {
      const direction = sortDirection === "asc" ? 1 : -1;
      switch (sortKey) {
        case "rank":
          return direction * ((left.rank ?? Number.POSITIVE_INFINITY) - (right.rank ?? Number.POSITIVE_INFINITY));
        case "ticker":
          return direction * compareText(left.ticker, right.ticker);
        case "company":
          return direction * compareText(left.company_name, right.company_name);
        case "weight":
          return direction * (left.target_weight - right.target_weight);
        case "action":
          return direction * compareText(left.action, right.action);
        case "data": {
          const priceComparison = compareText(left.price_data_source ?? "missing", right.price_data_source ?? "missing");
          if (priceComparison !== 0) {
            return direction * priceComparison;
          }
          return (
            direction *
            compareText(left.fundamentals_source ?? "missing", right.fundamentals_source ?? "missing")
          );
        }
      }
    });
  }, [actionFilter, fundamentalsSourceFilter, positions, priceSourceFilter, query, sortDirection, sortKey]);

  if (!positions.length) {
    return <div className="panel p-5 text-sm text-ink/70">No portfolio positions available yet.</div>;
  }

  function toggleSort(nextKey: ModelSortKey) {
    if (sortKey === nextKey) {
      setSortDirection((current) => (current === "asc" ? "desc" : "asc"));
      return;
    }
    setSortKey(nextKey);
    setSortDirection(nextKey === "rank" ? "asc" : "desc");
  }

  function sortIndicator(key: ModelSortKey) {
    if (sortKey !== key) {
      return "";
    }
    return sortDirection === "asc" ? " ▲" : " ▼";
  }

  function resetTable() {
    setQuery("");
    setActionFilter("all");
    setPriceSourceFilter("all");
    setFundamentalsSourceFilter("all");
    setSortKey("rank");
    setSortDirection("asc");
  }

  return (
    <div className="panel">
      <div className="border-b border-border px-4 py-3 text-sm text-ink/70">
        Data shows price-source and fundamentals-source separately. <span>&quot;No fundamentals&quot;</span> means
        financial statement data has not been loaded yet for that row.
      </div>
      <div className="overflow-x-auto overflow-y-visible lg:overflow-visible">
        <div className="border-b border-border bg-panel px-4 py-3">
          <div className="flex flex-col gap-3">
            <label className="w-full max-w-xl">
              <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Find Ticker</span>
              <input
                className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Escape") {
                    setQuery("");
                  }
                }}
                placeholder="Search by ticker or company"
              />
            </label>
            <div className="grid gap-3 md:grid-cols-[180px_200px_220px_auto_auto] md:items-end">
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Action</span>
                <select
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={actionFilter}
                  onChange={(event) => setActionFilter(event.target.value)}
                >
                  {availableActionOptions.map((option) => (
                    <option key={option} value={option}>
                      {option === "all" ? "All actions" : option}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Price Source</span>
                <select
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={priceSourceFilter}
                  onChange={(event) => setPriceSourceFilter(event.target.value)}
                >
                  {availablePriceSourceOptions.map((option) => (
                    <option key={option} value={option}>
                      {option === "all" ? "All price sources" : option}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Fundamentals</span>
                <select
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={fundamentalsSourceFilter}
                  onChange={(event) => setFundamentalsSourceFilter(event.target.value)}
                >
                  {availableFundamentalsSourceOptions.map((option) => (
                    <option key={option} value={option}>
                      {option === "all" ? "All fundamentals" : option}
                    </option>
                  ))}
                </select>
              </label>
              <p className="text-sm text-ink/65">
                Showing {filteredPositions.length} of {positions.length} row{positions.length === 1 ? "" : "s"}.
              </p>
              <button
                type="button"
                className="rounded-2xl border border-border px-4 py-3 text-sm text-ink transition hover:border-ink/35 hover:text-ink md:justify-self-end"
                onClick={resetTable}
              >
                Reset table
              </button>
            </div>
          </div>
        </div>
        {filteredPositions.length === 0 ? (
          <div className="p-5 text-sm text-ink/70">No matching ticker or company found in this table.</div>
        ) : null}
        {filteredPositions.length > 0 ? (
          <table className="min-w-full divide-y divide-border text-sm">
            <thead className="text-left text-xs uppercase tracking-[0.18em] text-ink/70">
              <tr>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Rank${sortIndicator("rank")}`}
                    content="Where the stock landed after the model scored and filtered the universe. Rank 1 is the highest-ranked selected name."
                    onClick={() => toggleSort("rank")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Ticker${sortIndicator("ticker")}`}
                    content="The stock's market symbol, such as AMD or NVDA."
                    onClick={() => toggleSort("ticker")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Company${sortIndicator("company")}`}
                    content="The company name linked to the ticker symbol."
                    onClick={() => toggleSort("company")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Weight${sortIndicator("weight")}`}
                    content="The target share of the portfolio assigned to this stock. A 5.0% weight means the model wants 5% of the portfolio in that name."
                    onClick={() => toggleSort("weight")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Action${sortIndicator("action")}`}
                    content="What the model did in the latest rebalance: ADD means newly entered, KEEP means stayed, REMOVE means exited, and CASH means leftover capital parked in SGOV."
                    onClick={() => toggleSort("action")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Data${sortIndicator("data")}`}
                    content="The source of the stock's price history and financial statement data used by the model for this row."
                    onClick={() => toggleSort("data")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label="Reason"
                    content="A plain-English explanation of why the model added, kept, or removed the stock based on momentum, trend, quality, and risk inputs."
                  />
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border bg-panel">
              {filteredPositions.map((position) => (
                <tr key={`${position.ticker}-${position.rank ?? "na"}`}>
                  <td className="px-4 py-3">{position.rank ?? "-"}</td>
                  <td className="px-4 py-3 font-semibold">
                    <Link href={`/stocks/${position.ticker}`}>{position.ticker}</Link>
                  </td>
                  <td className="px-4 py-3">{position.company_name ?? "-"}</td>
                  <td className="px-4 py-3">{formatPercent(position.target_weight)}</td>
                  <td className="px-4 py-3">
                    <span title={actionTooltip(position.action)}>{actionDisplay(position.action)}</span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="space-y-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs uppercase tracking-[0.14em] text-ink/55">Price</span>
                        <SourceBadge source={position.price_data_source} kind="price" />
                      </div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs uppercase tracking-[0.14em] text-ink/55">Fundamentals</span>
                        <SourceBadge source={position.fundamentals_source} kind="fundamentals" />
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-ink/70">{position.explanation_short ?? "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}
      </div>
    </div>
  );
}
