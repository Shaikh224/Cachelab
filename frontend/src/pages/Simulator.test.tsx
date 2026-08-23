import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Simulator from "./Simulator";
import type { SimulateResponse } from "@/types/api";

const MOCK_RESPONSE: SimulateResponse = {
  workload_summary: {
    total_requests: 4,
    unique_keys: 3,
    unique_key_ratio: 0.75,
    most_frequent: [
      { key: "a", count: 2 },
      { key: "b", count: 1 },
      { key: "c", count: 1 },
    ],
  },
  results: [
    {
      algorithm: "LRU",
      capacity: 2,
      requests: 4,
      hits: 1,
      misses: 3,
      evictions: 1,
      expirations: 0,
      hit_rate: 0.25,
      miss_rate: 0.75,
      utilization: 1,
      simulation_execution_time_seconds: 0.001,
      trace: [
        { index: 0, key: "a", result: "miss", evicted_key: null, cache_state: ["a"] },
        { index: 1, key: "b", result: "miss", evicted_key: null, cache_state: ["b", "a"] },
        { index: 2, key: "a", result: "hit", evicted_key: null, cache_state: ["a", "b"] },
        { index: 3, key: "c", result: "miss", evicted_key: "b", cache_state: ["c", "a"] },
      ],
    },
    {
      algorithm: "LFU",
      capacity: 2,
      requests: 4,
      hits: 2,
      misses: 2,
      evictions: 1,
      expirations: 0,
      hit_rate: 0.5,
      miss_rate: 0.5,
      utilization: 1,
      simulation_execution_time_seconds: 0.001,
      trace: [],
    },
  ],
};

function renderSimulator() {
  return render(
    <MemoryRouter>
      <Simulator />
    </MemoryRouter>
  );
}

beforeEach(() => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({
      ok: true,
      json: async () => MOCK_RESPONSE,
    })
  );
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Simulator page", () => {
  it("shows an empty state before anything runs", () => {
    renderSimulator();
    expect(screen.getByText(/configure a workload to get started/i)).toBeInTheDocument();
  });

  it("runs a simulation and renders comparison results", async () => {
    const user = userEvent.setup();
    renderSimulator();

    await user.click(screen.getByRole("button", { name: /run simulation/i }));

    await waitFor(() => expect(screen.getByRole("table")).toBeInTheDocument());
    expect(screen.getAllByText("LRU").length).toBeGreaterThan(0);
    expect(screen.getAllByText("LFU").length).toBeGreaterThan(0);
    // LRU's hit rate (25.0%) shows up in both the metric tile and the table row.
    expect(screen.getAllByText("25.0%").length).toBeGreaterThanOrEqual(2);
  });

  it("switches the focused algorithm when a tab is clicked", async () => {
    const user = userEvent.setup();
    renderSimulator();

    await user.click(screen.getByRole("button", { name: /run simulation/i }));
    await waitFor(() => expect(screen.getByRole("table")).toBeInTheDocument());

    // Before switching focus, only the LRU tile (25.0%) reflects the metric tiles.
    await user.click(screen.getByRole("tab", { name: /lfu/i }));
    // LFU's hit rate AND miss rate are both 50% — the tile and table cell both render it.
    expect(screen.getAllByText("50.0%").length).toBeGreaterThanOrEqual(2);
  });

  it("shows an error banner when the API call fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 400,
        statusText: "Bad Request",
        json: async () => ({ detail: "num_requests must be a positive integer" }),
      })
    );
    const user = userEvent.setup();
    renderSimulator();

    await user.click(screen.getByRole("button", { name: /run simulation/i }));

    await waitFor(() =>
      expect(screen.getByText("num_requests must be a positive integer")).toBeInTheDocument()
    );
  });

  it("disables Run Simulation when no algorithms are selected", async () => {
    const user = userEvent.setup();
    renderSimulator();

    for (const id of ["LRU", "LFU", "FIFO", "Random"]) {
      await user.click(screen.getByRole("checkbox", { name: id }));
    }

    expect(screen.getByRole("button", { name: /run simulation/i })).toBeDisabled();
  });
});
