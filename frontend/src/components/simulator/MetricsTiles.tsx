import { Card } from "@/components/ui/Card";
import type { SimulationResult } from "@/types/api";

interface MetricsTilesProps {
  result: SimulationResult;
}

export function MetricsTiles({ result }: MetricsTilesProps) {
  const tiles = [
    { label: "Hit rate", value: `${(result.hit_rate * 100).toFixed(1)}%` },
    { label: "Miss rate", value: `${(result.miss_rate * 100).toFixed(1)}%` },
    { label: "Evictions", value: result.evictions.toLocaleString() },
    { label: "Requests", value: result.requests.toLocaleString() },
  ];

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
      {tiles.map((tile) => (
        <Card key={tile.label} variant="data">
          <p className="text-xs text-slate">{tile.label}</p>
          <p className="mt-1 font-display text-[32px] leading-none text-graphite">{tile.value}</p>
        </Card>
      ))}
    </div>
  );
}
