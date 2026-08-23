import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CHART, EMBER } from "@/lib/chartTheme";
import type { FrequencyEntry } from "@/types/api";
import { ChartCard } from "./ChartCard";

interface KeyFrequencyChartProps {
  mostFrequent: FrequencyEntry[];
}

export function KeyFrequencyChart({ mostFrequent }: KeyFrequencyChartProps) {
  return (
    <ChartCard title="Key frequency distribution" subtitle="Top keys by request count">
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={mostFrequent}>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART.grid} vertical={false} />
            <XAxis
              dataKey="key"
              tick={{ fontSize: 12, fill: CHART.axisText }}
              axisLine={{ stroke: CHART.grid }}
              tickLine={false}
            />
            <YAxis tick={{ fontSize: 12, fill: CHART.axisText }} axisLine={false} tickLine={false} width={40} />
            <Tooltip
              formatter={(value) => [value, "Requests"]}
              contentStyle={{ border: `1px solid ${CHART.tooltipBorder}`, borderRadius: 8, fontSize: 12 }}
            />
            <Bar dataKey="count" fill={EMBER} radius={[4, 4, 0, 0]} maxBarSize={24} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </ChartCard>
  );
}
