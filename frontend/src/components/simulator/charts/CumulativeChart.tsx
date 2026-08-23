import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { cumulativeHitsMisses, downsample } from "@/lib/deriveChartData";
import { CHART } from "@/lib/chartTheme";
import type { TraceEvent } from "@/types/api";
import { ChartCard } from "./ChartCard";

interface CumulativeChartProps {
  trace: TraceEvent[];
  algorithm: string;
}

export function CumulativeChart({ trace, algorithm }: CumulativeChartProps) {
  const data = downsample(cumulativeHitsMisses(trace));

  return (
    <ChartCard title="Cumulative hits vs. misses" subtitle={`${algorithm} · first ${trace.length.toLocaleString()} requests`}>
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 4, right: 12, bottom: 0, left: 0 }}>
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
              contentStyle={{ border: `1px solid ${CHART.tooltipBorder}`, borderRadius: 8, fontSize: 12 }}
            />
            <Legend wrapperStyle={{ fontSize: 12, color: CHART.axisText }} iconType="line" iconSize={14} />
            <Line type="monotone" dataKey="hits" name="Hits" stroke={CHART.hits} strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="misses" name="Misses" stroke={CHART.misses} strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </ChartCard>
  );
}
