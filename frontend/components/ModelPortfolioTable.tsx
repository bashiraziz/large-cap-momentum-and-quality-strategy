import Link from "next/link";

import { formatPercent } from "@/lib/formatters";
import { Position } from "@/lib/types";
import { SourceBadge } from "./SourceBadge";

type ModelPortfolioTableProps = {
  positions: Position[];
};

export function ModelPortfolioTable({ positions }: ModelPortfolioTableProps) {
  if (!positions.length) {
    return <div className="panel p-5 text-sm text-ink/70">No portfolio positions available yet.</div>;
  }

  return (
    <div className="panel overflow-hidden">
      <table className="min-w-full divide-y divide-border text-sm">
        <thead className="bg-canvas/80 text-left text-xs uppercase tracking-[0.18em] text-ink/70">
          <tr>
            <th className="px-4 py-3">Rank</th>
            <th className="px-4 py-3">Ticker</th>
            <th className="px-4 py-3">Company</th>
            <th className="px-4 py-3">Weight</th>
            <th className="px-4 py-3">Action</th>
            <th className="px-4 py-3">Data</th>
            <th className="px-4 py-3">Reason</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border bg-panel">
          {positions.map((position) => (
            <tr key={`${position.ticker}-${position.action}`}>
              <td className="px-4 py-3">{position.rank ?? "-"}</td>
              <td className="px-4 py-3 font-semibold">
                <Link href={`/stocks/${position.ticker}`}>{position.ticker}</Link>
              </td>
              <td className="px-4 py-3">{position.company_name ?? "-"}</td>
              <td className="px-4 py-3">{formatPercent(position.target_weight)}</td>
              <td className="px-4 py-3">{position.action}</td>
              <td className="px-4 py-3">
                <div className="flex flex-wrap gap-2">
                  <SourceBadge source={position.price_data_source} />
                  <SourceBadge source={position.fundamentals_source} />
                </div>
              </td>
              <td className="px-4 py-3 text-ink/70">{position.explanation_short ?? "N/A"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
