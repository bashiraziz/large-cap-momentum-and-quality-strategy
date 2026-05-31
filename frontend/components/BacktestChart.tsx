"use client";

import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { EquityCurvePoint } from "@/lib/types";

type BacktestChartProps = {
  points: EquityCurvePoint[];
};

export function BacktestChart({ points }: BacktestChartProps) {
  if (!points.length) {
    return <div className="panel p-5 text-sm text-ink/70">No equity-curve data available yet.</div>;
  }

  return (
    <div className="panel p-5">
      <p className="eyebrow">Model vs Benchmarks</p>
      <div className="mt-4 h-80">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points}>
            <XAxis dataKey="date" tickLine={false} axisLine={false} />
            <YAxis tickLine={false} axisLine={false} width={88} />
            <Tooltip />
            <Line type="monotone" dataKey="portfolio_value" stroke="#1f6f5f" strokeWidth={2.5} dot={false} />
            <Line type="monotone" dataKey="benchmark_spy_value" stroke="#172126" strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="benchmark_iwb_value" stroke="#b06a33" strokeWidth={1.7} dot={false} />
            <Line type="monotone" dataKey="benchmark_qqq_value" stroke="#7f8d67" strokeWidth={1.7} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

