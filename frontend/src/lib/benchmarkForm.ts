import type { WorkloadFormFields } from "@/lib/simulatorForm";
import type { AlgorithmId } from "@/types/api";

// Keep in sync by hand with backend/app/config.py MAX_BENCHMARK_CAPACITIES.
export const MAX_BENCHMARK_CAPACITIES = 8;

export interface BenchmarkFormState extends WorkloadFormFields {
  minCapacity: number;
  maxCapacity: number;
  points: number;
  ttlEnabled: boolean;
  ttl: number;
  algorithms: AlgorithmId[];
}

export const DEFAULT_BENCHMARK_FORM_STATE: BenchmarkFormState = {
  pattern: "zipf",
  numRequests: 20_000,
  numKeys: 500,
  seed: 1,
  hotKeyFraction: 0.2,
  hotTrafficFraction: 0.8,
  skew: 1.2,
  customData: "",
  minCapacity: 25,
  maxCapacity: 400,
  points: 6,
  ttlEnabled: false,
  ttl: 60,
  algorithms: ["LRU", "LFU", "FIFO", "Random"],
};

/** Evenly spaced integer capacities from `min` to `max` (inclusive),
 * deduplicated and capped at `MAX_BENCHMARK_CAPACITIES` to match the
 * backend's per-request limit. */
export function capacityRange(min: number, max: number, points: number): number[] {
  const lo = Math.max(1, Math.min(min, max));
  const hi = Math.max(lo, Math.max(min, max));
  const n = Math.max(2, Math.min(Math.round(points), MAX_BENCHMARK_CAPACITIES));

  if (hi === lo) return [lo];

  const step = (hi - lo) / (n - 1);
  const values = new Set<number>();
  for (let i = 0; i < n; i++) {
    values.add(Math.round(lo + step * i));
  }
  return Array.from(values).sort((a, b) => a - b);
}
