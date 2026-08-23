import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CHART, EMBER } from "@/lib/chartTheme";
import type { SimulationResult } from "@/types/api";
import { ChartCard } from "./ChartCard";

interface HitRateChartProps {
  results: SimulationResult[];
}

/** Single metric (hit rate) across categories the axis already labels —
 * per the color-formula "nominal categorical, one series" rule, every bar
 * takes the same brand hue rather than a per-category color. */
export function HitRateChart({ results }: HitRateChartProps) {
  const data = results.map((r) => ({ algorithm: r.algorithm, hitRate: Math.round(r.hit_rate * 1000) / 10 }));

  return (
    <ChartCard title="Hit rate by algorithm">
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART.grid} vertical={false} />
            <XAxis
              dataKey="algorithm"
              tick={{ fontSize: 12, fill: CHART.axisText }}
              axisLine={{ stroke: CHART.grid }}
              tickLine={false}
            />
            <YAxis
              unit="%"
              tick={{ fontSize: 12, fill: CHART.axisText }}
              axisLine={false}
              tickLine={false}
              width={40}
            />
            <Tooltip
              formatter={(value) => [`${value}%`, "Hit rate"]}
              contentStyle={{ border: `1px solid ${CHART.tooltipBorder}`, borderRadius: 8, fontSize: 12 }}
            />
            <Bar dataKey="hitRate" fill={EMBER} radius={[4, 4, 0, 0]} maxBarSize={24} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </ChartCard>
  );
}
