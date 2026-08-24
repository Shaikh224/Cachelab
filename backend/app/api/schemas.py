from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from app.config import (
    DEFAULT_TRACE_LIMIT,
    MAX_BENCHMARK_CAPACITIES,
    MAX_CACHE_CAPACITY,
    MAX_CUSTOM_WORKLOAD_CHARS,
    MAX_SIMULATION_REQUESTS,
    MAX_TRACE_LIMIT,
    MAX_UNIQUE_KEYS,
)


class WorkloadPattern(str, Enum):
    uniform = "uniform"
    hot_key = "hot_key"
    sequential = "sequential"
    zipf = "zipf"
    custom = "custom"


class Algorithm(str, Enum):
    LRU = "LRU"
    LFU = "LFU"
    FIFO = "FIFO"
    Random = "Random"


class WorkloadConfig(BaseModel):
    pattern: WorkloadPattern
    num_requests: int = Field(default=10_000, gt=0, le=MAX_SIMULATION_REQUESTS)
    num_keys: int = Field(default=100, gt=0, le=MAX_UNIQUE_KEYS)
    seed: int = 0

    # hot_key-specific
    hot_key_fraction: Optional[float] = Field(default=None, gt=0, le=1)
    hot_traffic_fraction: Optional[float] = Field(default=None, ge=0, le=1)

    # zipf-specific
    skew: Optional[float] = Field(default=None, ge=0)

    # custom-specific
    custom_data: Optional[str] = Field(default=None, max_length=MAX_CUSTOM_WORKLOAD_CHARS)

    @model_validator(mode="after")
    def _validate_pattern_specific_fields(self) -> "WorkloadConfig":
        if self.pattern == WorkloadPattern.custom and not (self.custom_data and self.custom_data.strip()):
            raise ValueError("custom_data is required and non-empty when pattern is 'custom'")
        return self


class WorkloadSummarySchema(BaseModel):
    total_requests: int
    unique_keys: int
    unique_key_ratio: float
    most_frequent: List[Dict[str, object]]


class WorkloadInfoSchema(BaseModel):
    pattern: str
    size: int
    params: Dict[str, object]


class WorkloadGenerateResponse(BaseModel):
    workload: WorkloadInfoSchema
    summary: WorkloadSummarySchema


class SimulateRequest(BaseModel):
    workload: WorkloadConfig
    capacity: int = Field(gt=0, le=MAX_CACHE_CAPACITY)
    algorithms: List[Algorithm] = Field(min_length=1)
    ttl: Optional[float] = Field(default=None, gt=0)
    seed: Optional[int] = None
    capture_trace: bool = False
    trace_limit: int = Field(default=DEFAULT_TRACE_LIMIT, gt=0, le=MAX_TRACE_LIMIT)


class SimulationResultSchema(BaseModel):
    algorithm: str
    capacity: int
    requests: int
    hits: int
    misses: int
    evictions: int
    expirations: int
    hit_rate: float
    miss_rate: float
    utilization: float
    simulation_execution_time_seconds: float
    trace: Optional[List[Dict[str, object]]] = None


class SimulateResponse(BaseModel):
    workload_summary: WorkloadSummarySchema
    results: List[SimulationResultSchema]


class BenchmarkRequest(BaseModel):
    workload: WorkloadConfig
    capacities: List[int] = Field(min_length=1, max_length=MAX_BENCHMARK_CAPACITIES)
    algorithms: List[Algorithm] = Field(min_length=1)
    ttl: Optional[float] = Field(default=None, gt=0)
    seed: Optional[int] = None

    @field_validator("capacities")
    @classmethod
    def _validate_capacities(cls, value: List[int]) -> List[int]:
        for capacity in value:
            if capacity <= 0 or capacity > MAX_CACHE_CAPACITY:
                raise ValueError(f"each capacity must be between 1 and {MAX_CACHE_CAPACITY}")
        return sorted(set(value))


class BenchmarkPoint(BaseModel):
    capacity: int
    results: List[SimulationResultSchema]


class BenchmarkResponse(BaseModel):
    workload_summary: WorkloadSummarySchema
    points: List[BenchmarkPoint]


class AnalyzeRequest(BaseModel):
    workload: WorkloadConfig
    capacity: int = Field(gt=0, le=MAX_CACHE_CAPACITY)
    ttl: Optional[float] = Field(default=None, gt=0)
    seed: Optional[int] = None


class RecommendationSchema(BaseModel):
    recommended_algorithm: str
    hit_rate: float
    reasons: List[str]
    workload_signals: Dict[str, float]
    ranked: List[SimulationResultSchema]


class AnalyzeResponse(BaseModel):
    workload_summary: WorkloadSummarySchema
    recommendation: RecommendationSchema


class AlgorithmInfo(BaseModel):
    id: str
    name: str
    description: str
    complexity: Dict[str, str]


class AlgorithmsResponse(BaseModel):
    algorithms: List[AlgorithmInfo]


class HealthResponse(BaseModel):
    status: str
    version: str
