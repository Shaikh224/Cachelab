import { algorithmColor } from "@/lib/chartTheme";
import type { BenchmarkPoint } from "@/types/api";

interface BenchmarkTableProps {
  points: BenchmarkPoint[];
  algorithms: string[];
}

export function BenchmarkTable({ points, algorithms }: BenchmarkTableProps) {
  return (
    <div className="overflow-x-auto border border-mist">
      <table className="w-full min-w-[560px] border-collapse text-sm">
        <thead>
          <tr className="border-b border-mist bg-fog text-left text-xs uppercase tracking-[0.06em] text-slate">
            <th className="px-4 py-3 font-display font-normal">Capacity</th>
            {algorithms.map((id) => (
              <th key={id} className="px-4 py-3 font-display font-normal">
                <span className="flex items-center gap-2">
                  <span
                    className="h-2 w-2 rounded-full"
                    style={{ backgroundColor: algorithmColor(id) }}
                    aria-hidden="true"
                  />
                  {id}
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {points.map((point) => {
            const best = Math.max(...point.results.map((r) => r.hit_rate));
            return (
              <tr key={point.capacity} className="border-b border-mist last:border-b-0">
                <td className="px-4 py-3 font-display tabular-nums text-graphite">{point.capacity}</td>
                {algorithms.map((id) => {
                  const result = point.results.find((r) => r.algorithm === id);
                  if (!result) {
                    return (
                      <td key={id} className="px-4 py-3 text-slate">
                        —
                      </td>
                    );
                  }
                  return (
                    <td key={id} className="px-4 py-3 tabular-nums text-graphite">
                      {(result.hit_rate * 100).toFixed(1)}%
                      {result.hit_rate === best && (
                        <span className="ml-2 text-xs font-medium uppercase tracking-[0.04em] text-brass">
                          Best
                        </span>
                      )}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
