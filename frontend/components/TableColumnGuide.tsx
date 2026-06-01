type TableColumnGuideEntry = {
  column: string;
  computation: string;
  purpose: string;
  meaning: string;
};

type TableColumnGuideProps = {
  title: string;
  intro: string;
  entries: TableColumnGuideEntry[];
};

export function TableColumnGuide({ title, intro, entries }: TableColumnGuideProps) {
  return (
    <details className="panel overflow-hidden">
      <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-ink">
        {title}
      </summary>
      <div className="border-t border-border px-5 py-4 text-sm text-ink/75">
        <p className="max-w-3xl">{intro}</p>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-border text-sm">
          <thead className="text-left text-xs uppercase tracking-[0.18em] text-ink/70">
            <tr>
              <th className="bg-canvas/95 px-5 py-3">Column</th>
              <th className="bg-canvas/95 px-5 py-3">How It Is Computed</th>
              <th className="bg-canvas/95 px-5 py-3">Purpose</th>
              <th className="bg-canvas/95 px-5 py-3">What It Tells The User</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border bg-panel">
            {entries.map((entry) => (
              <tr key={entry.column}>
                <td className="px-5 py-4 font-semibold text-ink">{entry.column}</td>
                <td className="px-5 py-4">{entry.computation}</td>
                <td className="px-5 py-4">{entry.purpose}</td>
                <td className="px-5 py-4">{entry.meaning}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}
