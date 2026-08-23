import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AlertTriangle, Loader2 } from "lucide-react";
import { ApiError, runSimulation } from "@/lib/api";
import type { SimulateRequest, SimulationResult } from "@/types/api";
import { Card } from "@/components/ui/Card";

type DemoState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; results: SimulationResult[] };

const DEMO_REQUEST: SimulateRequest = {
  workload: { pattern: "zipf", num_requests: 20_000, num_keys: 500, skew: 1.1, seed: 7 },
  capacity: 100,
  algorithms: ["LRU", "LFU", "FIFO", "Random"],
};

/** This is a real call to the FastAPI backend, not a canned/fake number —
 * it's the simplest possible proof that the whole stack actually works. */
export function LiveDemoCard() {
  const [state, setState] = useState<DemoState>({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    runSimulation(DEMO_REQUEST)
      .then((res) => {
        if (!cancelled) setState({ status: "ready", results: res.results });
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          const message = err instanceof ApiError ? err.message : "Something went wrong.";
          setState({ status: "error", message });
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <Card variant="data" className="w-full">
      <div className="mb-4 flex items-center justify-between gap-4">
        <h3 className="font-display text-lg text-graphite">Live hit rate — Zipf workload</h3>
        <span className="whitespace-nowrap text-xs text-slate">20,000 requests · capacity 100</span>
      </div>

      {state.status === "loading" && (
        <div className="flex h-48 items-center justify-center gap-2 text-sm text-slate">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          Running simulation on the backend…
        </div>
      )}

      {state.status === "error" && (
        <div className="flex h-48 flex-col items-center justify-center gap-2 text-center text-sm text-steel">
          <AlertTriangle className="h-5 w-5 text-ember" aria-hidden="true" />
          <p>{state.message}</p>
          <p className="text-xs text-slate">Start the backend at http://127.0.0.1:8000 to see live results.</p>
        </div>
      )}

      {state.status === "ready" && (
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={state.results.map((r) => ({
                algorithm: r.algorithm,
                hitRate: Math.round(r.hit_rate * 1000) / 10,
              }))}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e8e8e8" vertical={false} />
              <XAxis
                dataKey="algorithm"
                tick={{ fontSize: 12, fill: "#4d4d4d" }}
                axisLine={{ stroke: "#e8e8e8" }}
                tickLine={false}
              />
              <YAxis unit="%" tick={{ fontSize: 12, fill: "#4d4d4d" }} axisLine={false} tickLine={false} width={40} />
              <Tooltip
                formatter={(value) => [`${value}%`, "Hit rate"]}
                contentStyle={{ border: "1px solid #e8e8e8", borderRadius: 8, fontSize: 12 }}
              />
              <Bar dataKey="hitRate" fill="#ff682c" radius={[4, 4, 0, 0]} maxBarSize={48} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </Card>
  );
}
