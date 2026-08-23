import { useEffect, useState } from "react";
import { AlertTriangle, Loader2, SlidersHorizontal } from "lucide-react";
import { EmptyState } from "@/components/ui/EmptyState";
import { WorkloadForm } from "@/components/simulator/WorkloadForm";
import { WorkloadSummaryPanel } from "@/components/simulator/WorkloadSummaryPanel";
import { MetricsTiles } from "@/components/simulator/MetricsTiles";
import { AlgorithmTabs } from "@/components/simulator/AlgorithmTabs";
import { ComparisonTable } from "@/components/simulator/ComparisonTable";
import { CacheVisualizer } from "@/components/simulator/CacheVisualizer";
import { HitRateChart } from "@/components/simulator/charts/HitRateChart";
import { CapacitySweepChart } from "@/components/simulator/charts/CapacitySweepChart";
import { CumulativeChart } from "@/components/simulator/charts/CumulativeChart";
import { EvictionsChart } from "@/components/simulator/charts/EvictionsChart";
import { KeyFrequencyChart } from "@/components/simulator/charts/KeyFrequencyChart";
import { ChartCard } from "@/components/simulator/charts/ChartCard";
import { useSimulation } from "@/hooks/useSimulation";
import { useWorkloadPreview } from "@/hooks/useWorkloadPreview";
import { DEFAULT_FORM_STATE, type SimulatorFormState } from "@/lib/simulatorForm";

export default function Simulator() {
  const [form, setForm] = useState<SimulatorFormState>(DEFAULT_FORM_STATE);
  const [focused, setFocused] = useState<string>("LRU");
  const { main, sweep, run } = useSimulation();
  const { preview, load: loadPreview } = useWorkloadPreview();

  function updateForm(patch: Partial<SimulatorFormState>) {
    setForm((prev) => ({ ...prev, ...patch }));
  }

  useEffect(() => {
    if (main.status === "success" && main.data.results.length > 0) {
      const algorithms = main.data.results.map((r) => r.algorithm);
      if (!algorithms.includes(focused)) setFocused(algorithms[0]);
    }
    // Only re-sync when a new result set arrives — not on every `focused` change.
  }, [main]);

  const focusedResult =
    main.status === "success" ? main.data.results.find((r) => r.algorithm === focused) : undefined;

  return (
    <div className="mx-auto max-w-page px-6 py-10">
      <div>
        <h1 className="font-display text-4xl tracking-[-0.02em] text-graphite">Simulator</h1>
        <p className="mt-2 max-w-xl text-steel">
          Configure a workload, choose which policies to compare, and run them side by side.
        </p>
      </div>

      <div className="mt-8 grid gap-8 lg:grid-cols-[280px_1fr]">
        <aside className="lg:sticky lg:top-24 lg:self-start">
          <WorkloadForm
            form={form}
            onChange={updateForm}
            onPreview={() => loadPreview(form)}
            onRun={() => run(form)}
            isPreviewing={preview.status === "loading"}
            isRunning={main.status === "loading"}
          />
        </aside>

        <div className="flex flex-col gap-6">
          {main.status === "idle" && preview.status === "idle" && (
            <EmptyState
              icon={SlidersHorizontal}
              title="Configure a workload to get started"
              description="Choose a pattern in the sidebar, then preview it or run a full simulation to compare LRU, LFU, FIFO, and Random."
            />
          )}

          {preview.status === "error" && main.status !== "success" && (
            <ErrorBanner message={preview.message} />
          )}

          {preview.status === "success" && main.status !== "success" && (
            <WorkloadSummaryPanel summary={preview.data.summary} />
          )}

          {main.status === "loading" && (
            <div className="flex items-center gap-2 border border-mist bg-fog px-4 py-10 text-sm text-slate">
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Running simulation on the backend…
            </div>
          )}

          {main.status === "error" && <ErrorBanner message={main.message} />}

          {main.status === "success" && focusedResult && (
            <>
              <WorkloadSummaryPanel summary={main.data.workload_summary} />

              <div className="flex flex-wrap items-center justify-between gap-3">
                <AlgorithmTabs
                  algorithms={main.data.results.map((r) => r.algorithm)}
                  focused={focused}
                  onFocus={setFocused}
                />
              </div>

              <MetricsTiles result={focusedResult} />

              <ComparisonTable results={main.data.results} focused={focused} />

              <div className="grid gap-6 lg:grid-cols-2">
                <HitRateChart results={main.data.results} />
                <KeyFrequencyChart mostFrequent={main.data.workload_summary.most_frequent} />

                {sweep.status === "success" && (
                  <div className="lg:col-span-2">
                    <CapacitySweepChart points={sweep.data} algorithms={main.data.results.map((r) => r.algorithm)} />
                  </div>
                )}
                {sweep.status === "loading" && (
                  <div className="lg:col-span-2">
                    <ChartCard title="Hit rate vs. cache capacity">
                      <div className="flex h-64 items-center justify-center gap-2 text-sm text-slate">
                        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                        Sweeping capacities…
                      </div>
                    </ChartCard>
                  </div>
                )}
                {sweep.status === "error" && (
                  <div className="lg:col-span-2">
                    <ChartCard title="Hit rate vs. cache capacity">
                      <div className="flex h-64 items-center justify-center text-sm text-steel">{sweep.message}</div>
                    </ChartCard>
                  </div>
                )}

                {focusedResult.trace && (
                  <>
                    <CumulativeChart trace={focusedResult.trace} algorithm={focused} />
                    <EvictionsChart trace={focusedResult.trace} algorithm={focused} />
                  </>
                )}
              </div>

              {focusedResult.trace && (
                <CacheVisualizer
                  trace={focusedResult.trace}
                  algorithm={focused}
                  capacity={focusedResult.capacity}
                  totalRequests={focusedResult.requests}
                />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

function ErrorBanner({ message }: { message: string }) {
  return (
    <div className="flex items-start gap-3 border border-mist bg-fog px-4 py-4 text-sm text-steel">
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-ember" aria-hidden="true" />
      <div>
        <p className="text-graphite">Something went wrong.</p>
        <p className="mt-0.5">{message}</p>
      </div>
    </div>
  );
}
