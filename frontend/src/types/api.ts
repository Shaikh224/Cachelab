/**
 * Mirrors backend/app/api/schemas.py. Keep these two in sync by hand —
 * there's no generated-client step in this project yet.
 */

export type WorkloadPattern = "uniform" | "hot_key" | "sequential" | "zipf" | "custom";

export type AlgorithmId = "LRU" | "LFU" | "FIFO" | "Random";

export interface WorkloadConfig {
  pattern: WorkloadPattern;
  num_requests?: number;
  num_keys?: number;
  seed?: number;
  hot_key_fraction?: number;
  hot_traffic_fraction?: number;
  skew?: number;
  custom_data?: string;
}

export interface FrequencyEntry {
  key: string;
  count: number;
}

export interface WorkloadSummary {
  total_requests: number;
  unique_keys: number;
  unique_key_ratio: number;
  most_frequent: FrequencyEntry[];
}

export interface WorkloadInfo {
  pattern: string;
  size: number;
  params: Record<string, unknown>;
}

export interface WorkloadGenerateResponse {
  workload: WorkloadInfo;
  summary: WorkloadSummary;
}

export interface SimulateRequest {
  workload: WorkloadConfig;
  capacity: number;
  algorithms: AlgorithmId[];
  ttl?: number;
  seed?: number;
  capture_trace?: boolean;
  trace_limit?: number;
}

export interface TraceEvent {
  index: number;
  key: string;
  result: "hit" | "miss";
  evicted_key: string | null;
  cache_state: string[];
}

export interface SimulationResult {
  algorithm: string;
  capacity: number;
  requests: number;
  hits: number;
  misses: number;
  evictions: number;
  expirations: number;
  hit_rate: number;
  miss_rate: number;
  utilization: number;
  simulation_execution_time_seconds: number;
  trace: TraceEvent[] | null;
}

export interface SimulateResponse {
  workload_summary: WorkloadSummary;
  results: SimulationResult[];
}

export interface BenchmarkRequest {
  workload: WorkloadConfig;
  capacities: number[];
  algorithms: AlgorithmId[];
  ttl?: number;
  seed?: number;
}

export interface BenchmarkPoint {
  capacity: number;
  results: SimulationResult[];
}

export interface BenchmarkResponse {
  workload_summary: WorkloadSummary;
  points: BenchmarkPoint[];
}

export interface AnalyzeRequest {
  workload: WorkloadConfig;
  capacity: number;
  ttl?: number;
  seed?: number;
}

export interface WorkloadSignals {
  unique_key_ratio: number;
  top_key_concentration: number;
  capacity_coverage: number;
}

export interface Recommendation {
  recommended_algorithm: AlgorithmId;
  hit_rate: number;
  reasons: string[];
  workload_signals: WorkloadSignals;
  ranked: SimulationResult[];
}

export interface AnalyzeResponse {
  workload_summary: WorkloadSummary;
  recommendation: Recommendation;
}

export interface AlgorithmComplexity {
  get: string;
  put: string;
  eviction: string;
}

export interface AlgorithmInfo {
  id: AlgorithmId;
  name: string;
  description: string;
  complexity: AlgorithmComplexity;
}

export interface AlgorithmsResponse {
  algorithms: AlgorithmInfo[];
}

export interface HealthResponse {
  status: string;
  version: string;
}
