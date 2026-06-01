type SourceBadgeProps = {
  source: string | null | undefined;
  kind?: "price" | "fundamentals";
};

const sourceStyles: Record<string, string> = {
  polygon: "bg-emerald-100 text-emerald-900",
  alpha_vantage: "bg-sky-100 text-sky-900",
  sec_edgar: "bg-indigo-100 text-indigo-900",
  sample: "bg-amber-100 text-amber-900",
  synthetic: "bg-rose-100 text-rose-900",
};

function displayLabel(source: string | null | undefined, kind: "price" | "fundamentals"): string {
  const normalized = source ?? "missing";
  if (normalized === "missing") {
    return kind === "fundamentals" ? "No fundamentals" : "No price data";
  }
  if (normalized === "alpha_vantage") {
    return "Alpha Vantage";
  }
  if (normalized === "sec_edgar") {
    return "SEC filings";
  }
  return normalized.replaceAll("_", " ");
}

export function SourceBadge({ source, kind = "price" }: SourceBadgeProps) {
  const normalized = source ?? "missing";
  const classes = sourceStyles[normalized] ?? "bg-stone-100 text-stone-800";
  const label = displayLabel(source, kind);

  return (
    <span
      title={label}
      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold uppercase tracking-[0.14em] ${classes}`}
    >
      {label}
    </span>
  );
}
