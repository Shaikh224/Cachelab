import { Play } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Field } from "@/components/ui/Field";
import { Input, Select, Textarea } from "@/components/ui/Input";
import { cn } from "@/lib/cn";
import type { BenchmarkFormState } from "@/lib/benchmarkForm";
import type { AlgorithmId, WorkloadPattern } from "@/types/api";

const PATTERNS: { value: WorkloadPattern; label: string }[] = [
  { value: "uniform", label: "Uniform" },
  { value: "hot_key", label: "Hot Key" },
  { value: "sequential", label: "Sequential" },
  { value: "zipf", label: "Zipf" },
  { value: "custom", label: "Custom" },
];

const ALGORITHMS: AlgorithmId[] = ["LRU", "LFU", "FIFO", "Random"];

interface BenchmarkFormProps {
  form: BenchmarkFormState;
  onChange: (patch: Partial<BenchmarkFormState>) => void;
  onRun: () => void;
  isRunning: boolean;
}

export function BenchmarkForm({ form, onChange, onRun, isRunning }: BenchmarkFormProps) {
  const isCustom = form.pattern === "custom";
  const canRun = form.algorithms.length > 0 && (!isCustom || form.customData.trim().length > 0);

  function toggleAlgorithm(id: AlgorithmId) {
    const next = form.algorithms.includes(id)
      ? form.algorithms.filter((a) => a !== id)
      : [...form.algorithms, id];
    onChange({ algorithms: next });
  }

  return (
    <form
      className="flex flex-col gap-6"
      onSubmit={(e) => {
        e.preventDefault();
        onRun();
      }}
    >
      <div>
        <h2 className="font-display text-sm uppercase tracking-[0.06em] text-slate">Workload</h2>
        <div className="mt-3 flex flex-col gap-4">
          <Field label="Pattern" htmlFor="pattern">
            <Select
              id="pattern"
              value={form.pattern}
              onChange={(e) => onChange({ pattern: e.target.value as WorkloadPattern })}
            >
              {PATTERNS.map((p) => (
                <option key={p.value} value={p.value}>
                  {p.label}
                </option>
              ))}
            </Select>
          </Field>

          {isCustom ? (
            <Field label="Keys" htmlFor="custom-data" hint="Comma-separated or one key per line">
              <Textarea
                id="custom-data"
                placeholder="A,B,A,C,A,D,B,A"
                value={form.customData}
                onChange={(e) => onChange({ customData: e.target.value })}
              />
            </Field>
          ) : (
            <>
              <Field label="Requests" htmlFor="num-requests">
                <Input
                  id="num-requests"
                  type="number"
                  min={1}
                  value={form.numRequests}
                  onChange={(e) => onChange({ numRequests: Number(e.target.value) })}
                />
              </Field>
              <Field label="Unique keys" htmlFor="num-keys">
                <Input
                  id="num-keys"
                  type="number"
                  min={1}
                  value={form.numKeys}
                  onChange={(e) => onChange({ numKeys: Number(e.target.value) })}
                />
              </Field>

              {form.pattern === "hot_key" && (
                <>
                  <Field label="Hot key fraction" htmlFor="hot-key-fraction" hint="Share of keys that are 'hot'">
                    <Input
                      id="hot-key-fraction"
                      type="number"
                      min={0.01}
                      max={1}
                      step={0.05}
                      value={form.hotKeyFraction}
                      onChange={(e) => onChange({ hotKeyFraction: Number(e.target.value) })}
                    />
                  </Field>
                  <Field
                    label="Hot traffic fraction"
                    htmlFor="hot-traffic-fraction"
                    hint="Share of requests they receive"
                  >
                    <Input
                      id="hot-traffic-fraction"
                      type="number"
                      min={0}
                      max={1}
                      step={0.05}
                      value={form.hotTrafficFraction}
                      onChange={(e) => onChange({ hotTrafficFraction: Number(e.target.value) })}
                    />
                  </Field>
                </>
              )}

              {form.pattern === "zipf" && (
                <Field label="Skew" htmlFor="skew" hint="Higher = more concentrated on top-ranked keys">
                  <Input
                    id="skew"
                    type="number"
                    min={0}
                    step={0.1}
                    value={form.skew}
                    onChange={(e) => onChange({ skew: Number(e.target.value) })}
                  />
                </Field>
              )}

              <Field label="Seed" htmlFor="seed" hint="Same seed reproduces the same workload">
                <Input
                  id="seed"
                  type="number"
                  value={form.seed}
                  onChange={(e) => onChange({ seed: Number(e.target.value) })}
                />
              </Field>
            </>
          )}
        </div>
      </div>

      <div className="border-t border-mist pt-6">
        <h2 className="font-display text-sm uppercase tracking-[0.06em] text-slate">Capacity sweep</h2>
        <div className="mt-3 flex flex-col gap-4">
          <Field label="Min capacity" htmlFor="min-capacity">
            <Input
              id="min-capacity"
              type="number"
              min={1}
              value={form.minCapacity}
              onChange={(e) => onChange({ minCapacity: Number(e.target.value) })}
            />
          </Field>
          <Field label="Max capacity" htmlFor="max-capacity">
            <Input
              id="max-capacity"
              type="number"
              min={1}
              value={form.maxCapacity}
              onChange={(e) => onChange({ maxCapacity: Number(e.target.value) })}
            />
          </Field>
          <Field label="Points" htmlFor="points" hint="How many capacities to sample, up to 8">
            <Input
              id="points"
              type="number"
              min={2}
              max={8}
              value={form.points}
              onChange={(e) => onChange({ points: Number(e.target.value) })}
            />
          </Field>

          <div className="flex items-center gap-2">
            <input
              id="ttl-enabled"
              type="checkbox"
              className="h-4 w-4 accent-graphite"
              checked={form.ttlEnabled}
              onChange={(e) => onChange({ ttlEnabled: e.target.checked })}
            />
            <label htmlFor="ttl-enabled" className="text-sm text-graphite">
              Enable TTL
            </label>
          </div>
          {form.ttlEnabled && (
            <Field label="TTL (synthetic time units)" htmlFor="ttl">
              <Input
                id="ttl"
                type="number"
                min={1}
                value={form.ttl}
                onChange={(e) => onChange({ ttl: Number(e.target.value) })}
              />
            </Field>
          )}
        </div>
      </div>

      <div className="border-t border-mist pt-6">
        <h2 className="font-display text-sm uppercase tracking-[0.06em] text-slate">Algorithms</h2>
        <div className="mt-3 flex flex-col gap-2">
          {ALGORITHMS.map((id) => (
            <label key={id} className="flex items-center gap-2 text-sm text-graphite">
              <input
                type="checkbox"
                className="h-4 w-4 accent-graphite"
                checked={form.algorithms.includes(id)}
                onChange={() => toggleAlgorithm(id)}
              />
              {id}
            </label>
          ))}
        </div>
      </div>

      <div className="border-t border-mist pt-6">
        <Button type="submit" disabled={!canRun || isRunning} className={cn("w-full", isRunning && "opacity-60")}>
          <Play className="h-4 w-4" aria-hidden="true" />
          {isRunning ? "Running…" : "Run Benchmark"}
        </Button>
      </div>
    </form>
  );
}
