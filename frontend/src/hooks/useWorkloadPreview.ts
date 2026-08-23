import { useCallback, useState } from "react";
import { ApiError, generateWorkload } from "@/lib/api";
import { buildWorkloadConfig, type SimulatorFormState } from "@/lib/simulatorForm";
import type { WorkloadGenerateResponse } from "@/types/api";
import type { AsyncState } from "./useSimulation";

export function useWorkloadPreview() {
  const [preview, setPreview] = useState<AsyncState<WorkloadGenerateResponse>>({ status: "idle" });

  const load = useCallback((form: SimulatorFormState) => {
    setPreview({ status: "loading" });
    generateWorkload(buildWorkloadConfig(form))
      .then((data) => setPreview({ status: "success", data }))
      .catch((err: unknown) => {
        const message = err instanceof ApiError ? err.message : "Something went wrong.";
        setPreview({ status: "error", message });
      });
  }, []);

  return { preview, load };
}
