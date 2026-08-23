import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { CacheVisualizer } from "./CacheVisualizer";
import type { TraceEvent } from "@/types/api";

const TRACE: TraceEvent[] = [
  { index: 0, key: "a", result: "miss", evicted_key: null, cache_state: ["a"] },
  { index: 1, key: "b", result: "miss", evicted_key: null, cache_state: ["b", "a"] },
  { index: 2, key: "a", result: "hit", evicted_key: null, cache_state: ["a", "b"] },
];

describe("CacheVisualizer", () => {
  it("shows the first step initially", () => {
    render(<CacheVisualizer trace={TRACE} algorithm="LRU" capacity={2} totalRequests={3} />);
    expect(screen.getByText("Request 1 / 3")).toBeInTheDocument();
    expect(screen.getByText("Miss")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
  });

  it("advances to the next step and updates hit/miss", async () => {
    const user = userEvent.setup();
    render(<CacheVisualizer trace={TRACE} algorithm="LRU" capacity={2} totalRequests={3} />);

    await user.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Request 2 / 3")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Request 3 / 3")).toBeInTheDocument();
    expect(screen.getByText("Hit")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
  });

  it("resets back to the first step", async () => {
    const user = userEvent.setup();
    render(<CacheVisualizer trace={TRACE} algorithm="LRU" capacity={2} totalRequests={3} />);

    await user.click(screen.getByRole("button", { name: "Next" }));
    await user.click(screen.getByRole("button", { name: "Reset" }));

    expect(screen.getByText("Request 1 / 3")).toBeInTheDocument();
  });

  it("steps back with Previous", async () => {
    const user = userEvent.setup();
    render(<CacheVisualizer trace={TRACE} algorithm="LRU" capacity={2} totalRequests={3} />);

    await user.click(screen.getByRole("button", { name: "Next" }));
    await user.click(screen.getByRole("button", { name: "Previous" }));

    expect(screen.getByText("Request 1 / 3")).toBeInTheDocument();
  });

  it("renders nothing for an empty trace", () => {
    const { container } = render(
      <CacheVisualizer trace={[]} algorithm="LRU" capacity={2} totalRequests={0} />
    );
    expect(container).toBeEmptyDOMElement();
  });
});
