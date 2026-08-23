import { useApiHealth } from "@/hooks/useApiHealth";
import { cn } from "@/lib/cn";

const LABEL: Record<string, string> = {
  checking: "Checking API…",
  online: "API connected",
  offline: "API unreachable",
};

const DOT: Record<string, string> = {
  checking: "bg-slate animate-pulse",
  online: "bg-ember",
  offline: "bg-steel",
};

export function ApiStatusBadge() {
  const status = useApiHealth();
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-slate" role="status">
      <span className={cn("h-1.5 w-1.5 rounded-full", DOT[status])} aria-hidden="true" />
      {LABEL[status]}
    </span>
  );
}
