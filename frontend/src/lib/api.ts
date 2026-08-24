import type {
  AlgorithmsResponse,
  AnalyzeRequest,
  AnalyzeResponse,
  BenchmarkRequest,
  BenchmarkResponse,
  HealthResponse,
  SimulateRequest,
  SimulateResponse,
  WorkloadConfig,
  WorkloadGenerateResponse,
} from "@/types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export class ApiError extends Error {
  status: number;
  detail: unknown;

  constructor(status: number, detail: unknown) {
    super(typeof detail === "string" ? detail : `Request failed with status ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiError(0, "Could not reach the CacheLab API. Is the backend running?");
  }

  if (!res.ok) {
    let detail: unknown = res.statusText;
    try {
      const body = await res.json();
      detail = body?.detail ?? detail;
    } catch {
      // response wasn't JSON — fall back to statusText
    }
    throw new ApiError(res.status, detail);
  }

  return (await res.json()) as T;
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/api/health");
}

export function getAlgorithms(): Promise<AlgorithmsResponse> {
  return request<AlgorithmsResponse>("/api/algorithms");
}

export function generateWorkload(config: WorkloadConfig): Promise<WorkloadGenerateResponse> {
  return request<WorkloadGenerateResponse>("/api/workloads/generate", {
    method: "POST",
    body: JSON.stringify(config),
  });
}

export function runSimulation(payload: SimulateRequest): Promise<SimulateResponse> {
  return request<SimulateResponse>("/api/simulate", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runBenchmark(payload: BenchmarkRequest): Promise<BenchmarkResponse> {
  return request<BenchmarkResponse>("/api/benchmark", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runAnalysis(payload: AnalyzeRequest): Promise<AnalyzeResponse> {
  return request<AnalyzeResponse>("/api/analyze", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
