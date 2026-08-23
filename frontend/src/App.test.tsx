import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

beforeEach(() => {
  // The app is offline in this test — Landing's live demo card and the
  // footer's API status badge both hit the network on mount, so make sure
  // that fails predictably instead of making a real request.
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("network unavailable")));
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>
  );
}

describe("App routing", () => {
  it("renders the landing page hero at /", () => {
    renderAt("/");
    expect(screen.getByRole("heading", { name: /understand how your cache behaves/i })).toBeInTheDocument();
  });

  it("renders the simulator page at /simulator", () => {
    renderAt("/simulator");
    expect(screen.getByRole("heading", { name: "Simulator" })).toBeInTheDocument();
  });

  it("renders the benchmark page at /benchmark", () => {
    renderAt("/benchmark");
    expect(screen.getByRole("heading", { name: "Benchmark" })).toBeInTheDocument();
  });

  it("renders a 404 page for unknown routes", () => {
    renderAt("/nope");
    expect(screen.getByRole("heading", { name: "Page not found" })).toBeInTheDocument();
  });
});
