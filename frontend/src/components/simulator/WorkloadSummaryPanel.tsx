import { Card } from "@/components/ui/Card";
import type { WorkloadSummary } from "@/types/api";

interface WorkloadSummaryPanelProps {
  summary: WorkloadSummary;
}

export function WorkloadSummaryPanel({ summary }: WorkloadSummaryPanelProps) {
  return (
    <Card variant="data">
      <h3 className="font-display text-sm uppercase tracking-[0.06em] text-slate">Workload</h3>
      <div className="mt-3 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Total requests" value={summary.total_requests.toLocaleString()} />
        <Stat label="Unique keys" value={summary.unique_keys.toLocaleString()} />
        <Stat label="Unique key ratio" value={`${(summary.unique_key_ratio * 100).toFixed(1)}%`} />
        <Stat label="Top key share" value={topKeyShare(summary)} />
      </div>

      {summary.most_frequent.length > 0 && (
        <div className="mt-5">
          <p className="text-xs uppercase tracking-[0.06em] text-slate">Most frequent keys</p>
          <ul className="mt-2 flex flex-col gap-1.5">
            {summary.most_frequent.slice(0, 5).map((entry) => (
              <li key={entry.key} className="flex items-center gap-3 text-sm">
                <span className="w-20 shrink-0 truncate font-mono text-graphite">{entry.key}</span>
                <div className="h-1.5 flex-1 bg-fog">
                  <div
                    className="h-full bg-ember"
                    style={{
                      width: `${(entry.count / summary.most_frequent[0].count) * 100}%`,
                    }}
                  />
                </div>
                <span className="w-14 shrink-0 text-right text-slate">{entry.count.toLocaleString()}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </Card>
  );
}

function topKeyShare(summary: WorkloadSummary): string {
  if (summary.most_frequent.length === 0 || summary.total_requests === 0) return "—";
  const share = summary.most_frequent[0].count / summary.total_requests;
  return `${(share * 100).toFixed(1)}%`;
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-slate">{label}</p>
      <p className="mt-0.5 font-display text-xl text-graphite">{value}</p>
    </div>
  );
}
