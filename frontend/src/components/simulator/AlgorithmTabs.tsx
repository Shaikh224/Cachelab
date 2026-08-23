import { algorithmColor } from "@/lib/chartTheme";
import { cn } from "@/lib/cn";

interface AlgorithmTabsProps {
  algorithms: string[];
  focused: string;
  onFocus: (algorithm: string) => void;
}

/** Lets the reader pick which algorithm's trace/metrics are "in focus" for
 * the tiles, table row highlight, and step-through visualizer below. */
export function AlgorithmTabs({ algorithms, focused, onFocus }: AlgorithmTabsProps) {
  return (
    <div role="tablist" aria-label="Focused algorithm" className="inline-flex gap-1 bg-ash p-1">
      {algorithms.map((id) => {
        const isActive = id === focused;
        return (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={isActive}
            onClick={() => onFocus(id)}
            className={cn(
              "flex items-center gap-2 px-3 py-1.5 font-display text-sm transition-colors",
              isActive ? "bg-canvas text-graphite" : "text-slate hover:text-graphite"
            )}
          >
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: algorithmColor(id) }}
              aria-hidden="true"
            />
            {id}
          </button>
        );
      })}
    </div>
  );
}
