import { algorithmColor } from "@/lib/chartTheme";
import { cn } from "@/lib/cn";
import type { SimulationResult } from "@/types/api";

interface ComparisonTableProps {
  results: SimulationResult[];
  focused: string;
}

export function ComparisonTable({ results, focused }: ComparisonTableProps) {
  const best = Math.max(...results.map((r) => r.hit_rate));

  return (
    <div className="overflow-x-auto border border-mist">
      <table className="w-full min-w-[560px] border-collapse text-sm">
        <thead>
          <tr className="border-b border-mist bg-fog text-left text-xs uppercase tracking-[0.06em] text-slate">
            <th className="px-4 py-3 font-display font-normal">Algorithm</th>
            <th className="px-4 py-3 font-display font-normal">Hit rate</th>
            <th className="px-4 py-3 font-display font-normal">Miss rate</th>
            <th className="px-4 py-3 font-display font-normal">Evictions</th>
            <th className="px-4 py-3 font-display font-normal">Execution</th>
          </tr>
        </thead>
        <tbody>
          {results.map((r) => (
            <tr
              key={r.algorithm}
              className={cn("border-b border-mist last:border-b-0", r.algorithm === focused && "bg-fog/60")}
            >
              <td className="px-4 py-3">
                <span className="flex items-center gap-2 font-display text-graphite">
                  <span
                    className="h-2 w-2 rounded-full"
                    style={{ backgroundColor: algorithmColor(r.algorithm) }}
                    aria-hidden="true"
                  />
                  {r.algorithm}
                </span>
              </td>
              <td className="px-4 py-3 tabular-nums text-graphite">
                {(r.hit_rate * 100).toFixed(1)}%
                {r.hit_rate === best && (
                  <span className="ml-2 text-xs font-medium uppercase tracking-[0.04em] text-brass">Best</span>
                )}
              </td>
              <td className="px-4 py-3 tabular-nums text-steel">{(r.miss_rate * 100).toFixed(1)}%</td>
              <td className="px-4 py-3 tabular-nums text-steel">{r.evictions.toLocaleString()}</td>
              <td className="px-4 py-3 tabular-nums text-slate">
                {(r.simulation_execution_time_seconds * 1000).toFixed(1)} ms
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
