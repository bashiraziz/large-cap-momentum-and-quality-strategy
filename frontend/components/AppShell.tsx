import Link from "next/link";
import { BarChart3, Database, LineChart, Settings2 } from "lucide-react";
import { PropsWithChildren } from "react";

import { DisclaimerBanner } from "./DisclaimerBanner";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/model", label: "Current Model", icon: LineChart },
  { href: "/backtest", label: "Backtest", icon: LineChart },
  { href: "/data-health", label: "Data Health", icon: Database },
  { href: "/settings", label: "Settings", icon: Settings2 },
];

export function AppShell({ children }: PropsWithChildren) {
  return (
    <div className="mx-auto min-h-screen max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
      <header className="mb-8 rounded-[2rem] border border-border bg-panel/95 px-6 py-6 shadow-card">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-3xl">
            <p className="eyebrow">Research Platform</p>
            <Link href="/" className="mt-2 block font-serif text-4xl font-semibold text-ink">
              Porterhouse-Inspired Equity Model
            </Link>
            <p className="mt-3 max-w-2xl text-sm text-ink/75">
              Transparent large-cap momentum plus quality research with deterministic ranking, monthly rebalances, and
              a visible cash proxy when too few names qualify.
            </p>
          </div>
          <nav className="flex flex-wrap gap-3">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className="inline-flex items-center gap-2 rounded-full border border-border bg-canvas px-4 py-2 text-sm font-medium text-ink hover:bg-accentSoft"
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>
      </header>
      <div className="mb-8">
        <DisclaimerBanner />
      </div>
      <main>{children}</main>
    </div>
  );
}

