"use client";

import { useMemo, useState } from "react";

import { formatFilterStatus } from "@/lib/displayText";
import { formatNumber, formatPercent } from "@/lib/formatters";
import { FactorScore } from "@/lib/types";
import { InfoTooltip } from "./InfoTooltip";
import { SourceBadge } from "./SourceBadge";

type FactorScoreTableProps = {
  scores: FactorScore[];
};

type FactorSortKey =
  | "ticker"
  | "company"
  | "final"
  | "momentum"
  | "quality"
  | "trend"
  | "risk"
  | "mom_12_1"
  | "fcf_margin"
  | "liabilities_to_assets"
  | "data"
  | "status";
type SortDirection = "asc" | "desc";

const stickyHeaderClass = "sticky top-0 z-20 bg-canvas/95 px-4 py-3 backdrop-blur";

function compareText(left: string | null | undefined, right: string | null | undefined) {
  return (left ?? "").localeCompare(right ?? "");
}

export function FactorScoreTable({ scores }: FactorScoreTableProps) {
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [priceSourceFilter, setPriceSourceFilter] = useState("all");
  const [fundamentalsSourceFilter, setFundamentalsSourceFilter] = useState("all");
  const [riskMaxFilter, setRiskMaxFilter] = useState("");
  const [liabilitiesMaxPercentFilter, setLiabilitiesMaxPercentFilter] = useState("");
  const [sortKey, setSortKey] = useState<FactorSortKey>("final");
  const [sortDirection, setSortDirection] = useState<SortDirection>("desc");

  const availablePriceSourceOptions = useMemo(
    () => ["all", ...Array.from(new Set(scores.map((score) => score.price_data_source ?? "missing"))).sort()],
    [scores],
  );
  const availableFundamentalsSourceOptions = useMemo(
    () => ["all", ...Array.from(new Set(scores.map((score) => score.fundamentals_source ?? "missing"))).sort()],
    [scores],
  );

  const filteredScores = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    const parsedRiskMax = riskMaxFilter.trim() === "" ? null : Number(riskMaxFilter);
    const parsedLiabilitiesMaxPercent =
      liabilitiesMaxPercentFilter.trim() === "" ? null : Number(liabilitiesMaxPercentFilter);

    const matched = scores.filter((score) => {
      const ticker = score.ticker.toLowerCase();
      const company = (score.company_name ?? "").toLowerCase();
      const queryMatch = !normalizedQuery || ticker.includes(normalizedQuery) || company.includes(normalizedQuery);
      const statusMatch =
        statusFilter === "all" ||
        (statusFilter === "eligible" ? score.passed_filters : !score.passed_filters);
      const priceSource = score.price_data_source ?? "missing";
      const priceMatch = priceSourceFilter === "all" || priceSource === priceSourceFilter;
      const fundamentalsSource = score.fundamentals_source ?? "missing";
      const fundamentalsMatch =
        fundamentalsSourceFilter === "all" || fundamentalsSource === fundamentalsSourceFilter;
      const riskMatch =
        parsedRiskMax === null || (!Number.isNaN(parsedRiskMax) && score.risk_score <= parsedRiskMax);
      const liabilitiesMatch =
        parsedLiabilitiesMaxPercent === null ||
        (!Number.isNaN(parsedLiabilitiesMaxPercent) &&
          score.liabilities_to_assets !== null &&
          score.liabilities_to_assets !== undefined &&
          score.liabilities_to_assets <= parsedLiabilitiesMaxPercent / 100);
      return queryMatch && statusMatch && priceMatch && fundamentalsMatch && riskMatch && liabilitiesMatch;
    });

    return [...matched].sort((left, right) => {
      const direction = sortDirection === "asc" ? 1 : -1;
      switch (sortKey) {
        case "ticker":
          return direction * compareText(left.ticker, right.ticker);
        case "company":
          return direction * compareText(left.company_name, right.company_name);
        case "final":
          return direction * (left.final_score - right.final_score);
        case "momentum":
          return direction * (left.price_momentum_score - right.price_momentum_score);
        case "quality":
          return direction * (left.quality_score - right.quality_score);
        case "trend":
          return direction * (left.trend_score - right.trend_score);
        case "risk":
          return direction * (left.risk_score - right.risk_score);
        case "mom_12_1":
          return direction * ((left.mom_12_1 ?? Number.NEGATIVE_INFINITY) - (right.mom_12_1 ?? Number.NEGATIVE_INFINITY));
        case "fcf_margin":
          return (
            direction *
            ((left.free_cash_flow_margin ?? Number.NEGATIVE_INFINITY) -
              (right.free_cash_flow_margin ?? Number.NEGATIVE_INFINITY))
          );
        case "liabilities_to_assets":
          return (
            direction *
            ((left.liabilities_to_assets ?? Number.NEGATIVE_INFINITY) -
              (right.liabilities_to_assets ?? Number.NEGATIVE_INFINITY))
          );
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
        case "status":
          return direction * compareText(formatFilterStatus(left), formatFilterStatus(right));
      }
    });
  }, [
    fundamentalsSourceFilter,
    liabilitiesMaxPercentFilter,
    priceSourceFilter,
    query,
    riskMaxFilter,
    scores,
    sortDirection,
    sortKey,
    statusFilter,
  ]);

  if (!scores.length) {
    return <div className="panel p-5 text-sm text-ink/70">No factor scores available yet.</div>;
  }

  function toggleSort(nextKey: FactorSortKey) {
    if (sortKey === nextKey) {
      setSortDirection((current) => (current === "asc" ? "desc" : "asc"));
      return;
    }
    setSortKey(nextKey);
    setSortDirection(
      nextKey === "ticker" || nextKey === "company" || nextKey === "data" || nextKey === "status" ? "asc" : "desc",
    );
  }

  function sortIndicator(key: FactorSortKey) {
    if (sortKey !== key) {
      return "";
    }
    return sortDirection === "asc" ? " ▲" : " ▼";
  }

  function resetTable() {
    setQuery("");
    setStatusFilter("all");
    setPriceSourceFilter("all");
    setFundamentalsSourceFilter("all");
    setRiskMaxFilter("");
    setLiabilitiesMaxPercentFilter("");
    setSortKey("final");
    setSortDirection("desc");
  }

  return (
    <div className="panel">
      <div className="border-b border-border px-4 py-3 text-sm text-ink/70">
        The Data column shows two sources for each row: Price first, then Fundamentals. <span>&quot;No
        fundamentals&quot;</span> means the app has not loaded company financial statement data for that stock yet.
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
            <div className="grid gap-3 md:grid-cols-[180px_200px_220px_160px_170px_auto_auto] md:items-end">
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Status</span>
                <select
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={statusFilter}
                  onChange={(event) => setStatusFilter(event.target.value)}
                >
                  <option value="all">All statuses</option>
                  <option value="eligible">Eligible only</option>
                  <option value="filtered">Filtered only</option>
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
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Risk ≤</span>
                <input
                  type="number"
                  step="0.01"
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={riskMaxFilter}
                  onChange={(event) => setRiskMaxFilter(event.target.value)}
                  placeholder="e.g. 0"
                />
              </label>
              <label>
                <span className="mb-2 block text-xs uppercase tracking-[0.16em] text-ink/55">Liab / Assets % ≤</span>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  className="w-full rounded-2xl border border-border bg-canvas px-4 py-3 text-sm text-ink outline-none transition focus:border-ink/40"
                  value={liabilitiesMaxPercentFilter}
                  onChange={(event) => setLiabilitiesMaxPercentFilter(event.target.value)}
                  placeholder="e.g. 33"
                />
              </label>
              <p className="text-sm text-ink/65">
                Showing {filteredScores.length} of {scores.length} row{scores.length === 1 ? "" : "s"}.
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
        {filteredScores.length === 0 ? (
          <div className="p-5 text-sm text-ink/70">No matching ticker or company found in this table.</div>
        ) : null}
        {filteredScores.length > 0 ? (
          <table className="min-w-full divide-y divide-border text-sm">
            <thead className="text-left text-xs uppercase tracking-[0.18em] text-ink/70">
              <tr>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Ticker${sortIndicator("ticker")}`}
                    content="The stock's market symbol. This identifies the security being scored."
                    onClick={() => toggleSort("ticker")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Company${sortIndicator("company")}`}
                    content="The human-readable company name behind the ticker symbol."
                    onClick={() => toggleSort("company")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Final${sortIndicator("final")}`}
                    content="The overall model score used to rank the screened universe. It combines momentum, quality, trend, and risk."
                    onClick={() => toggleSort("final")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Momentum${sortIndicator("momentum")}`}
                    content="The composite price-momentum score built from 12-1, 6-1, and 3-month momentum."
                    onClick={() => toggleSort("momentum")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Quality${sortIndicator("quality")}`}
                    content="The fundamentals score based on growth, free-cash-flow margin, and profitability checks."
                    onClick={() => toggleSort("quality")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Trend${sortIndicator("trend")}`}
                    content="The technical trend-confirmation score based on the stock's position versus its 50-day and 200-day moving averages."
                    onClick={() => toggleSort("trend")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Risk${sortIndicator("risk")}`}
                    content="The risk score. Lower realized volatility scores better, so a stronger value means less volatility drag."
                    onClick={() => toggleSort("risk")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`12-1 Mom${sortIndicator("mom_12_1")}`}
                    content="The raw 12-month momentum signal excluding the most recent month."
                    onClick={() => toggleSort("mom_12_1")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`FCF Margin${sortIndicator("fcf_margin")}`}
                    content="Free cash flow divided by revenue. It shows how efficiently the business turns sales into cash."
                    onClick={() => toggleSort("fcf_margin")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Liab / Assets${sortIndicator("liabilities_to_assets")}`}
                    content="Total liabilities divided by total assets. Higher percentages generally mean more balance-sheet leverage."
                    onClick={() => toggleSort("liabilities_to_assets")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Data${sortIndicator("data")}`}
                    content="The source of the price history and fundamentals used to compute this row."
                    onClick={() => toggleSort("data")}
                  />
                </th>
                <th className={stickyHeaderClass}>
                  <InfoTooltip
                    label={`Status${sortIndicator("status")}`}
                    content="Whether the stock passed the model's eligibility rules or was filtered out."
                    onClick={() => toggleSort("status")}
                  />
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border bg-panel">
              {filteredScores.map((score) => (
                <tr key={`${score.ticker}-${score.rebalance_run_id}`}>
                  <td className="px-4 py-3 font-semibold">{score.ticker}</td>
                  <td className="px-4 py-3">{score.company_name ?? "-"}</td>
                  <td className="px-4 py-3">{formatNumber(score.final_score)}</td>
                  <td className="px-4 py-3">{formatNumber(score.price_momentum_score)}</td>
                  <td className="px-4 py-3">{formatNumber(score.quality_score)}</td>
                  <td className="px-4 py-3">{formatNumber(score.trend_score)}</td>
                  <td className="px-4 py-3">{formatNumber(score.risk_score)}</td>
                  <td className="px-4 py-3">{formatPercent(score.mom_12_1)}</td>
                  <td className="px-4 py-3">{formatPercent(score.free_cash_flow_margin)}</td>
                  <td className="px-4 py-3">{formatPercent(score.liabilities_to_assets)}</td>
                  <td className="px-4 py-3">
                    <div className="space-y-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs uppercase tracking-[0.14em] text-ink/55">Price</span>
                        <SourceBadge source={score.price_data_source} kind="price" />
                      </div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs uppercase tracking-[0.14em] text-ink/55">Fundamentals</span>
                        <SourceBadge source={score.fundamentals_source} kind="fundamentals" />
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3">{formatFilterStatus(score)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}
      </div>
    </div>
  );
}
