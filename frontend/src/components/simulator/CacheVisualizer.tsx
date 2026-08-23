import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Pause, Play, RotateCcw, SkipBack, SkipForward } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { cn } from "@/lib/cn";
import type { TraceEvent } from "@/types/api";

interface CacheVisualizerProps {
  trace: TraceEvent[];
  algorithm: string;
  capacity: number;
  totalRequests: number;
}

const SPEEDS = [0.5, 1, 2, 4];
const BASE_INTERVAL_MS = 700;

export function CacheVisualizer({ trace, algorithm, capacity, totalRequests }: CacheVisualizerProps) {
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);

  // Reset the walkthrough whenever the focused algorithm's trace changes.
  useEffect(() => {
    setIndex(0);
    setPlaying(false);
  }, [algorithm, trace]);

  useEffect(() => {
    if (!playing) return;
    if (index >= trace.length - 1) {
      setPlaying(false);
      return;
    }
    const id = setTimeout(() => setIndex((i) => Math.min(i + 1, trace.length - 1)), BASE_INTERVAL_MS / speed);
    return () => clearTimeout(id);
  }, [playing, index, speed, trace.length]);

  if (trace.length === 0) return null;

  const step = trace[index];
  const isHit = step.result === "hit";

  return (
    <Card variant="data">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="font-display text-base text-graphite">Step through the cache</h3>
          <p className="text-xs text-slate">
            {algorithm} · capacity {capacity} · showing {trace.length.toLocaleString()} of{" "}
            {totalRequests.toLocaleString()} requests
          </p>
        </div>
        <span className="font-mono text-xs text-slate">
          Request {index + 1} / {trace.length}
        </span>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        <div>
          <p className="text-xs text-slate">Request</p>
          <p className="font-mono text-lg text-graphite">{step.key}</p>
        </div>
        <span
          className={cn(
            "px-2.5 py-1 font-display text-xs uppercase tracking-[0.06em]",
            isHit ? "bg-ember/10 text-ember" : "bg-fog text-steel"
          )}
        >
          {isHit ? "Hit" : "Miss"}
        </span>
        {step.evicted_key && (
          <span className="text-xs text-slate">
            evicted <span className="font-mono text-graphite">{step.evicted_key}</span>
          </span>
        )}
      </div>

      <div className="mt-5">
        <div className="flex items-center justify-between text-[11px] uppercase tracking-[0.06em] text-slate">
          <span>Most protected</span>
          <span>Next to evict</span>
        </div>
        <div className="mt-2 flex min-h-14 flex-wrap items-center gap-2 border border-mist bg-fog p-3">
          {step.cache_state.length === 0 && <span className="text-sm text-slate">Cache is empty</span>}
          {step.cache_state.map((key) => (
            <span
              key={key}
              className={cn(
                "border px-3 py-1.5 font-mono text-sm",
                key === step.key ? "border-ember bg-canvas text-graphite" : "border-mist bg-canvas text-steel"
              )}
            >
              {key}
            </span>
          ))}
        </div>
      </div>

      <input
        type="range"
        min={0}
        max={trace.length - 1}
        value={index}
        onChange={(e) => {
          setPlaying(false);
          setIndex(Number(e.target.value));
        }}
        className="mt-4 w-full accent-graphite"
        aria-label="Scrub through requests"
      />

      <div className="mt-3 flex flex-wrap items-center gap-2">
        <ControlButton
          label="Reset"
          onClick={() => {
            setPlaying(false);
            setIndex(0);
          }}
        >
          <RotateCcw className="h-4 w-4" aria-hidden="true" />
        </ControlButton>
        <ControlButton
          label="Previous"
          onClick={() => {
            setPlaying(false);
            setIndex((i) => Math.max(0, i - 1));
          }}
          disabled={index === 0}
        >
          <SkipBack className="h-4 w-4" aria-hidden="true" />
        </ControlButton>
        <ControlButton label={playing ? "Pause" : "Play"} onClick={() => setPlaying((p) => !p)} primary>
          {playing ? (
            <Pause className="h-4 w-4" aria-hidden="true" />
          ) : (
            <Play className="h-4 w-4" aria-hidden="true" />
          )}
        </ControlButton>
        <ControlButton
          label="Next"
          onClick={() => {
            setPlaying(false);
            setIndex((i) => Math.min(trace.length - 1, i + 1));
          }}
          disabled={index === trace.length - 1}
        >
          <SkipForward className="h-4 w-4" aria-hidden="true" />
        </ControlButton>

        <select
          aria-label="Playback speed"
          value={speed}
          onChange={(e) => setSpeed(Number(e.target.value))}
          className="ml-auto border border-mist bg-canvas px-2 py-1.5 text-sm text-graphite"
        >
          {SPEEDS.map((s) => (
            <option key={s} value={s}>
              {s}x
            </option>
          ))}
        </select>
      </div>
    </Card>
  );
}

function ControlButton({
  children,
  label,
  onClick,
  disabled,
  primary,
}: {
  children: ReactNode;
  label: string;
  onClick: () => void;
  disabled?: boolean;
  primary?: boolean;
}) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      onClick={onClick}
      disabled={disabled}
      className={cn(
        "flex h-9 w-9 items-center justify-center border transition-colors disabled:cursor-not-allowed disabled:opacity-40",
        primary
          ? "border-graphite bg-graphite text-canvas hover:bg-graphite/90"
          : "border-mist text-graphite hover:bg-ash"
      )}
    >
      {children}
    </button>
  );
}
