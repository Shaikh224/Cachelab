import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Benchmark from "./Benchmark";
import type { AnalyzeResponse, BenchmarkResponse, SimulationResult } from "@/types/api";

function makeResult(algorithm: string, capacity: number, hitRate: number): SimulationResult {
  return {
    algorithm,
    capacity,
    requests: 100,
    hits: Math.round(hitRate * 100),
    misses: 100 - Math.round(hitRate * 100),
    evictions: 5,
    expirations: 0,
    hit_rate: hitRate,
    miss_rate: 1 - hitRate,
    utilization: 1,
    simulation_execution_time_seconds: 0.001,
    trace: null,
  };
}

const BENCHMARK_RESPONSE: BenchmarkResponse = {
  workload_summary: {
    total_requests: 100,
    unique_keys: 40,
    unique_key_ratio: 0.4,
    most_frequent: [{ key: "a", count: 10 }],
  },
  points: [
    { capacity: 10, results: [makeResult("LRU", 10, 0.3), makeResult("FIFO", 10, 0.2)] },
    { capacity: 20, results: [makeResult("LRU", 20, 0.5), makeResult("FIFO", 20, 0.4)] },
  ],
};

const ANALYZE_RESPONSE: AnalyzeResponse = {
  workload_summary: BENCHMARK_RESPONSE.workload_summary,
  recommendation: {
    recommended_algorithm: "LRU",
    hit_rate: 0.5,
    reasons: ["LRU produced the highest hit rate in simulation (50.0%), ahead of FIFO at 40.0%."],
    workload_signals: { unique_key_ratio: 0.4, top_key_concentration: 0.3, capacity_coverage: 0.5 },
    ranked: [makeResult("LRU", 20, 0.5), makeResult("FIFO", 20, 0.4)],
  },
};

function renderBenchmark() {
  return render(
    <MemoryRouter>
      <Benchmark />
    </MemoryRouter>
  );
}

beforeEach(() => {
  vi.stubGlobal(
    "fetch",
    vi.fn((url: string) => {
      const body = url.includes("/api/analyze") ? ANALYZE_RESPONSE : BENCHMARK_RESPONSE;
      return Promise.resolve({ ok: true, json: async () => body });
    })
  );
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Benchmark page", () => {
  it("shows an empty state before anything runs", () => {
    renderBenchmark();
    expect(screen.getByText(/configure a capacity sweep to get started/i)).toBeInTheDocument();
  });

  it("runs a benchmark sweep and renders the results table plus advisor", async () => {
    const user = userEvent.setup();
    renderBenchmark();

    await user.click(screen.getByRole("button", { name: /run benchmark/i }));

    await waitFor(() => expect(screen.getByRole("table")).toBeInTheDocument());
    expect(screen.getAllByText("LRU").length).toBeGreaterThan(0);
    expect(screen.getAllByText("FIFO").length).toBeGreaterThan(0);

    await waitFor(() => expect(screen.getAllByText(/cache advisor/i).length).toBeGreaterThan(0));
    expect(
      screen.getByText(/LRU produced the highest hit rate in simulation/i)
    ).toBeInTheDocument();
  });

  it("shows an error banner when the benchmark call fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 400,
        statusText: "Bad Request",
        json: async () => ({ detail: "capacities must contain at least one value" }),
      })
    );
    const user = userEvent.setup();
    renderBenchmark();

    await user.click(screen.getByRole("button", { name: /run benchmark/i }));

    await waitFor(() =>
      expect(screen.getByText("capacities must contain at least one value")).toBeInTheDocument()
    );
  });

  it("disables Run Benchmark when no algorithms are selected", async () => {
    const user = userEvent.setup();
    renderBenchmark();

    for (const id of ["LRU", "LFU", "FIFO", "Random"]) {
      await user.click(screen.getByRole("checkbox", { name: id }));
    }

    expect(screen.getByRole("button", { name: /run benchmark/i })).toBeDisabled();
  });
});
