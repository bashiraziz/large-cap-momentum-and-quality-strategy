type SourceBadgeProps = {
  source: string | null | undefined;
};

const sourceStyles: Record<string, string> = {
  polygon: "bg-emerald-100 text-emerald-900",
  alpha_vantage: "bg-sky-100 text-sky-900",
  sec_edgar: "bg-indigo-100 text-indigo-900",
  sample: "bg-amber-100 text-amber-900",
  synthetic: "bg-rose-100 text-rose-900",
};

export function SourceBadge({ source }: SourceBadgeProps) {
  const normalized = source ?? "missing";
  const classes = sourceStyles[normalized] ?? "bg-stone-100 text-stone-800";

  return (
    <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold uppercase tracking-[0.14em] ${classes}`}>
      {normalized}
    </span>
  );
}

