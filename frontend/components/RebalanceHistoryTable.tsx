import { formatDate, formatPercent } from "@/lib/formatters";
import { RebalanceSummary } from "@/lib/types";

type RebalanceHistoryTableProps = {
  rows: RebalanceSummary[];
};

export function RebalanceHistoryTable({ rows }: RebalanceHistoryTableProps) {
  if (!rows.length) {
    return <div className="panel p-5 text-sm text-ink/70">No rebalance history available yet.</div>;
  }

  return (
    <div className="panel overflow-hidden">
      <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-border text-sm">
        <thead className="text-left text-xs uppercase tracking-[0.18em] text-ink/70">
          <tr>
            <th className="sticky top-0 z-10 bg-canvas/95 px-4 py-3 backdrop-blur">Date</th>
            <th className="sticky top-0 z-10 bg-canvas/95 px-4 py-3 backdrop-blur">Cash</th>
            <th className="sticky top-0 z-10 bg-canvas/95 px-4 py-3 backdrop-blur">Turnover</th>
            <th className="sticky top-0 z-10 bg-canvas/95 px-4 py-3 backdrop-blur">Status</th>
            <th className="sticky top-0 z-10 bg-canvas/95 px-4 py-3 backdrop-blur">Notes</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border bg-panel">
          {rows.map((row) => (
            <tr key={row.id}>
              <td className="px-4 py-3 font-medium">{formatDate(row.rebalance_date)}</td>
              <td className="px-4 py-3">{formatPercent(row.cash_weight)}</td>
              <td className="px-4 py-3">{formatPercent(row.turnover)}</td>
              <td className="px-4 py-3">{row.status}</td>
              <td className="px-4 py-3 text-ink/70">{row.notes ?? "N/A"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </div>
  );
}
