import { BarChart3 } from "lucide-react";
import { EmptyState } from "@/components/ui/EmptyState";

export default function Benchmark() {
  return (
    <div className="mx-auto max-w-page px-6 py-16">
      <h1 className="font-display text-4xl tracking-[-0.02em] text-graphite">Benchmark</h1>
      <p className="mt-2 max-w-xl text-steel">
        Sweep cache capacities across every policy against one workload and compare hit rate
        curves.
      </p>
      <div className="mt-10">
        <EmptyState
          icon={BarChart3}
          title="Capacity sweep is next"
          description="This page will run every algorithm across a range of capacities and chart hit rate vs. capacity, calling out the best configuration."
        />
      </div>
    </div>
  );
}
