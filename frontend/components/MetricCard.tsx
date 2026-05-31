type MetricCardProps = {
  label: string;
  value: string;
  detail?: string;
};

export function MetricCard({ label, value, detail }: MetricCardProps) {
  return (
    <div className="panel p-5">
      <p className="eyebrow">{label}</p>
      <p className="mt-3 text-3xl font-semibold text-ink">{value}</p>
      {detail ? <p className="mt-2 text-sm text-ink/65">{detail}</p> : null}
    </div>
  );
}

