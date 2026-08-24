import { useState } from "react";
import { AlertTriangle, BarChart3, Loader2 } from "lucide-react";
import { EmptyState } from "@/components/ui/EmptyState";
import { WorkloadSummaryPanel } from "@/components/simulator/WorkloadSummaryPanel";
import { CapacitySweepChart } from "@/components/charts/CapacitySweepChart";
import { BenchmarkForm } from "@/components/benchmark/BenchmarkForm";
import { BenchmarkTable } from "@/components/benchmark/BenchmarkTable";
import { AdvisorCard } from "@/components/benchmark/AdvisorCard";
import { useBenchmark } from "@/hooks/useBenchmark";
import { DEFAULT_BENCHMARK_FORM_STATE, type BenchmarkFormState } from "@/lib/benchmarkForm";

export default function Benchmark() {
  const [form, setForm] = useState<BenchmarkFormState>(DEFAULT_BENCHMARK_FORM_STATE);
  const { sweep, advisor, referenceCapacity, run } = useBenchmark();

  function updateForm(patch: Partial<BenchmarkFormState>) {
    setForm((prev) => ({ ...prev, ...patch }));
  }

  return (
    <div className="mx-auto max-w-page px-6 py-10">
      <div>
        <h1 className="font-display text-4xl tracking-[-0.02em] text-graphite">Benchmark</h1>
        <p className="mt-2 max-w-xl text-steel">
          Sweep cache capacities across every policy against one workload and compare hit rate
          curves.
        </p>
      </div>

      <div className="mt-8 grid gap-8 lg:grid-cols-[280px_1fr]">
        <aside className="lg:sticky lg:top-24 lg:self-start">
          <BenchmarkForm form={form} onChange={updateForm} onRun={() => run(form)} isRunning={sweep.status === "loading"} />
        </aside>

        <div className="flex flex-col gap-6">
          {sweep.status === "idle" && (
            <EmptyState
              icon={BarChart3}
              title="Configure a capacity sweep to get started"
              description="Choose a workload pattern and a capacity range in the sidebar, then run the benchmark to compare hit rate curves across policies."
            />
          )}

          {sweep.status === "loading" && (
            <div className="flex items-center gap-2 border border-mist bg-fog px-4 py-10 text-sm text-slate">
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Sweeping capacities on the backend…
            </div>
          )}

          {sweep.status === "error" && <ErrorBanner message={sweep.message} />}

          {sweep.status === "success" && (
            <>
              <WorkloadSummaryPanel summary={sweep.data.workload_summary} />

              <CapacitySweepChart
                points={sweep.data.points}
                algorithms={form.algorithms}
                subtitle={`Same workload, ${sweep.data.points.length} capacities from ${sweep.data.points[0]?.capacity} to ${sweep.data.points[sweep.data.points.length - 1]?.capacity}`}
              />

              <BenchmarkTable points={sweep.data.points} algorithms={form.algorithms} />

              {advisor.status === "loading" && (
                <div className="flex items-center gap-2 border border-mist bg-fog px-4 py-10 text-sm text-slate">
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  Analyzing workload…
                </div>
              )}
              {advisor.status === "error" && <ErrorBanner message={advisor.message} />}
              {advisor.status === "success" && referenceCapacity !== null && (
                <AdvisorCard data={advisor.data} capacity={referenceCapacity} />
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
