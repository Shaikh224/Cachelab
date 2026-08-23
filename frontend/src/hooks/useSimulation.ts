import { useCallback, useState } from "react";
import { ApiError, runSimulation } from "@/lib/api";
import { buildWorkloadConfig, sweepCapacities, type SimulatorFormState } from "@/lib/simulatorForm";
import type { SimulateResponse, SimulationResult } from "@/types/api";

const MAIN_TRACE_LIMIT = 500;

export type AsyncState<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "success"; data: T };

export interface CapacityPoint {
  capacity: number;
  results: SimulationResult[];
}

function errorMessage(err: unknown): string {
  return err instanceof ApiError ? err.message : "Something went wrong.";
}

export function useSimulation() {
  const [main, setMain] = useState<AsyncState<SimulateResponse>>({ status: "idle" });
  const [sweep, setSweep] = useState<AsyncState<CapacityPoint[]>>({ status: "idle" });

  const run = useCallback((form: SimulatorFormState) => {
    if (form.algorithms.length === 0) {
      setMain({ status: "error", message: "Select at least one algorithm." });
      return;
    }

    const workload = buildWorkloadConfig(form);
    const { algorithms, seed } = form;
    const ttl = form.ttlEnabled ? form.ttl : undefined;

    setMain({ status: "loading" });
    setSweep({ status: "loading" });

    runSimulation({
      workload,
      capacity: form.capacity,
      algorithms,
      ttl,
      seed,
      capture_trace: true,
      trace_limit: MAIN_TRACE_LIMIT,
    })
      .then((data) => setMain({ status: "success", data }))
      .catch((err: unknown) => setMain({ status: "error", message: errorMessage(err) }));

    const capacities = sweepCapacities(form.capacity);
    Promise.all(
      capacities.map((capacity) =>
        runSimulation({ workload, capacity, algorithms, ttl, seed, capture_trace: false }).then(
          (data): CapacityPoint => ({ capacity, results: data.results })
        )
      )
    )
      .then((points) => setSweep({ status: "success", data: points }))
      .catch((err: unknown) => setSweep({ status: "error", message: errorMessage(err) }));
  }, []);

  return { main, sweep, run };
}
