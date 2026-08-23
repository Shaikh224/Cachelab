import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { cumulativeEvictions, downsample } from "@/lib/deriveChartData";
import { CHART, EMBER } from "@/lib/chartTheme";
import type { TraceEvent } from "@/types/api";
import { ChartCard } from "./ChartCard";

interface EvictionsChartProps {
  trace: TraceEvent[];
  algorithm: string;
}

export function EvictionsChart({ trace, algorithm }: EvictionsChartProps) {
  const data = downsample(cumulativeEvictions(trace));

  return (
    <ChartCard title="Evictions over time" subtitle={`${algorithm} · first ${trace.length.toLocaleString()} requests`}>
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 4, right: 12, bottom: 0, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART.grid} vertical={false} />
            <XAxis
              dataKey="index"
              tick={{ fontSize: 12, fill: CHART.axisText }}
              axisLine={{ stroke: CHART.grid }}
              tickLine={false}
            />
            <YAxis tick={{ fontSize: 12, fill: CHART.axisText }} axisLine={false} tickLine={false} width={40} />
            <Tooltip
              labelFormatter={(label) => `Request #${label}`}
              formatter={(value) => [value, "Evictions"]}
              contentStyle={{ border: `1px solid ${CHART.tooltipBorder}`, borderRadius: 8, fontSize: 12 }}
            />
            <Area
              type="monotone"
              dataKey="evictions"
              stroke={EMBER}
              strokeWidth={2}
              fill={EMBER}
              fillOpacity={0.1}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </ChartCard>
  );
}
