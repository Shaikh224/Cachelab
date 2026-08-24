import { useCallback, useState } from "react";
import { ApiError, runAnalysis, runBenchmark } from "@/lib/api";
import { capacityRange, type BenchmarkFormState } from "@/lib/benchmarkForm";
import { buildWorkloadConfig } from "@/lib/simulatorForm";
import type { AsyncState } from "./useSimulation";
import type { AnalyzeResponse, BenchmarkResponse } from "@/types/api";

function errorMessage(err: unknown): string {
  return err instanceof ApiError ? err.message : "Something went wrong.";
}

export function useBenchmark() {
  const [sweep, setSweep] = useState<AsyncState<BenchmarkResponse>>({ status: "idle" });
  const [advisor, setAdvisor] = useState<AsyncState<AnalyzeResponse>>({ status: "idle" });
  const [referenceCapacity, setReferenceCapacity] = useState<number | null>(null);

  const run = useCallback((form: BenchmarkFormState) => {
    if (form.algorithms.length === 0) {
      setSweep({ status: "error", message: "Select at least one algorithm." });
      setAdvisor({ status: "idle" });
      return;
    }

    const workload = buildWorkloadConfig(form);
    const capacities = capacityRange(form.minCapacity, form.maxCapacity, form.points);
    const ttl = form.ttlEnabled ? form.ttl : undefined;
    const capacity = capacities[Math.floor((capacities.length - 1) / 2)];
    setReferenceCapacity(capacity);

    setSweep({ status: "loading" });
    setAdvisor({ status: "loading" });

    runBenchmark({ workload, capacities, algorithms: form.algorithms, ttl, seed: form.seed })
      .then((data) => setSweep({ status: "success", data }))
      .catch((err: unknown) => setSweep({ status: "error", message: errorMessage(err) }));

    runAnalysis({ workload, capacity, ttl, seed: form.seed })
      .then((data) => setAdvisor({ status: "success", data }))
      .catch((err: unknown) => setAdvisor({ status: "error", message: errorMessage(err) }));
  }, []);

  return { sweep, advisor, referenceCapacity, run };
}
