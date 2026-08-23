import type { TraceEvent } from "@/types/api";

export interface CumulativePoint {
  index: number;
  hits: number;
  misses: number;
}

export function cumulativeHitsMisses(trace: TraceEvent[]): CumulativePoint[] {
  let hits = 0;
  let misses = 0;
  return trace.map((event) => {
    if (event.result === "hit") hits += 1;
    else misses += 1;
    return { index: event.index, hits, misses };
  });
}

export interface EvictionPoint {
  index: number;
  evictions: number;
}

export function cumulativeEvictions(trace: TraceEvent[]): EvictionPoint[] {
  let evictions = 0;
  return trace.map((event) => {
    if (event.evicted_key) evictions += 1;
    return { index: event.index, evictions };
  });
}

/** Line charts stay readable and cheap to render even when the trace is
 * long — keep every point up to `maxPoints`, otherwise take an even
 * stride so the shape of the curve survives. Always keeps the last point
 * so the final cumulative value is never dropped. */
export function downsample<T>(data: T[], maxPoints = 200): T[] {
  if (data.length <= maxPoints) return data;
  const stride = Math.ceil(data.length / maxPoints);
  const sampled = data.filter((_, i) => i % stride === 0);
  const last = data[data.length - 1];
  if (sampled[sampled.length - 1] !== last) sampled.push(last);
  return sampled;
}
