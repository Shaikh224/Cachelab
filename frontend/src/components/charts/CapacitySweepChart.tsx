import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ChartCard } from "@/components/simulator/charts/ChartCard";
import { algorithmColor, CHART } from "@/lib/chartTheme";
import type { SimulationResult } from "@/types/api";

export interface HitRatePoint {
  capacity: number;
  results: SimulationResult[];
}

interface CapacitySweepChartProps {
  points: HitRatePoint[];
  algorithms: string[];
  subtitle?: string;
}

export function CapacitySweepChart({
  points,
  algorithms,
  subtitle = "Same workload, capacity swept around your configured value",
}: CapacitySweepChartProps) {
  const data = points.map((point) => {
    const row: Record<string, number> = { capacity: point.capacity };
    for (const result of point.results) {
      row[result.algorithm] = Math.round(result.hit_rate * 1000) / 10;
    }
    return row;
  });

  return (
    <ChartCard title="Hit rate vs. cache capacity" subtitle={subtitle}>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 4, right: 12, bottom: 0, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART.grid} vertical={false} />
            <XAxis
              dataKey="capacity"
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
              labelFormatter={(label) => `Capacity ${label}`}
              contentStyle={{ border: `1px solid ${CHART.tooltipBorder}`, borderRadius: 8, fontSize: 12 }}
            />
            <Legend wrapperStyle={{ fontSize: 12, color: CHART.axisText }} iconType="line" iconSize={14} />
            {algorithms.map((id) => (
              <Line
                key={id}
                type="monotone"
                dataKey={id}
                stroke={algorithmColor(id)}
                strokeWidth={2}
                dot={{ r: 4 }}
                activeDot={{ r: 5 }}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </ChartCard>
  );
}
