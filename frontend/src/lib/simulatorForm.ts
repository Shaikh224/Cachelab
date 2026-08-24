import type { AlgorithmId, WorkloadConfig, WorkloadPattern } from "@/types/api";

/** Fields shared by every page that configures a workload (Simulator,
 * Benchmark) — kept separate so `buildWorkloadConfig` can serve both
 * without either page's capacity/algorithm fields leaking into it. */
export interface WorkloadFormFields {
  pattern: WorkloadPattern;
  numRequests: number;
  numKeys: number;
  seed: number;
  hotKeyFraction: number;
  hotTrafficFraction: number;
  skew: number;
  customData: string;
}

export interface SimulatorFormState extends WorkloadFormFields {
  capacity: number;
  ttlEnabled: boolean;
  ttl: number;
  algorithms: AlgorithmId[];
}

export const DEFAULT_FORM_STATE: SimulatorFormState = {
  pattern: "zipf",
  numRequests: 20_000,
  numKeys: 500,
  seed: 1,
  hotKeyFraction: 0.2,
  hotTrafficFraction: 0.8,
  skew: 1.2,
  customData: "",
  capacity: 100,
  ttlEnabled: false,
  ttl: 60,
  algorithms: ["LRU", "LFU", "FIFO", "Random"],
};

export function buildWorkloadConfig(form: WorkloadFormFields): WorkloadConfig {
  if (form.pattern === "custom") {
    return { pattern: "custom", custom_data: form.customData };
  }

  const config: WorkloadConfig = {
    pattern: form.pattern,
    num_requests: form.numRequests,
    num_keys: form.numKeys,
    seed: form.seed,
  };

  if (form.pattern === "hot_key") {
    config.hot_key_fraction = form.hotKeyFraction;
    config.hot_traffic_fraction = form.hotTrafficFraction;
  } else if (form.pattern === "zipf") {
    config.skew = form.skew;
  }

  return config;
}

const CAPACITY_MULTIPLIERS = [0.25, 0.5, 1, 2, 4];

/** Capacity points for the "hit rate vs. capacity" sweep, centered on the
 * form's chosen capacity. Deduplicated and always includes the exact
 * chosen capacity (multiplier 1). */
export function sweepCapacities(baseCapacity: number): number[] {
  const values = new Set<number>();
  for (const multiplier of CAPACITY_MULTIPLIERS) {
    values.add(Math.max(1, Math.round(baseCapacity * multiplier)));
  }
  return Array.from(values).sort((a, b) => a - b);
}
