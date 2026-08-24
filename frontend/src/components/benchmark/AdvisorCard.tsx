import { Sparkles } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { algorithmColor } from "@/lib/chartTheme";
import type { AnalyzeResponse } from "@/types/api";

interface AdvisorCardProps {
  data: AnalyzeResponse;
  capacity: number;
}

export function AdvisorCard({ data, capacity }: AdvisorCardProps) {
  const { recommendation } = data;

  return (
    <Card variant="feature" className="!p-8 sm:!p-10">
      <span className="inline-flex items-center gap-1.5 text-xs font-medium uppercase tracking-[0.08em] text-brass">
        <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
        Cache Advisor · at capacity {capacity}
      </span>

      <p className="mt-3 max-w-lg text-sm leading-relaxed text-steel">
        The Cache Advisor runs every policy against this exact workload and ranks them by hit
        rate, so you get a straight answer instead of four charts to compare yourself. Every
        reason below cites a number from that run, not a guess.
      </p>

      <div className="mt-5 flex flex-wrap items-baseline gap-3">
        <h3 className="font-display text-3xl tracking-[-0.02em] text-graphite">
          {recommendation.recommended_algorithm}
        </h3>
        <span className="font-display text-lg text-steel">
          {(recommendation.hit_rate * 100).toFixed(1)}% hit rate
        </span>
      </div>

      <ul className="mt-5 flex flex-col gap-2">
        {recommendation.reasons.map((reason, i) => (
          <li key={i} className="flex items-start gap-2 text-sm leading-relaxed text-steel">
            <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-ember" aria-hidden="true" />
            {reason}
          </li>
        ))}
      </ul>

      <div className="mt-6 border-t border-mist/60 pt-5">
        <p className="text-xs uppercase tracking-[0.06em] text-slate">All policies ranked</p>
        <ol className="mt-2 flex flex-col gap-1.5">
          {recommendation.ranked.map((r, i) => (
            <li key={r.algorithm} className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-graphite">
                <span className="w-4 text-xs text-slate">{i + 1}</span>
                <span
                  className="h-2 w-2 rounded-full"
                  style={{ backgroundColor: algorithmColor(r.algorithm) }}
                  aria-hidden="true"
                />
                {r.algorithm}
              </span>
              <span className="tabular-nums text-steel">{(r.hit_rate * 100).toFixed(1)}%</span>
            </li>
          ))}
        </ol>
      </div>
    </Card>
  );
}
