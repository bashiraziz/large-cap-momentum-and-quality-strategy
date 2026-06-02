import { CircleHelp } from "lucide-react";

type InfoTooltipProps = {
  label: string;
  content: string;
  onClick?: () => void;
};

export function InfoTooltip({ label, content, onClick }: InfoTooltipProps) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <button
        type="button"
        onClick={onClick}
        className={onClick ? "cursor-pointer text-left hover:text-ink" : "text-left"}
      >
        {label}
      </button>
      <span className="group relative inline-flex">
        <CircleHelp
          aria-label={`${label} help`}
          className="h-3.5 w-3.5 text-ink/45 transition group-hover:text-ink/75"
        />
        <span
          role="tooltip"
          className="pointer-events-none absolute left-1/2 top-full z-20 mt-2 hidden w-64 -translate-x-1/2 rounded-2xl border border-border bg-panel px-3 py-2 text-[11px] font-normal normal-case tracking-normal text-ink shadow-lg group-hover:block"
        >
          <span className="block">{content}</span>
          {onClick ? (
            <span className="mt-2 block text-[10px] uppercase tracking-[0.12em] text-ink/55">
              Click the column label to sort.
            </span>
          ) : null}
        </span>
      </span>
    </span>
  );
}
