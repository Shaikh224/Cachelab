from fastapi import APIRouter, HTTPException

from app.config import API_VERSION
from app.simulation import run_algorithms
from app.workloads import summarize_workload

from .algorithms_info import ALGORITHM_METADATA
from .schemas import (
    AlgorithmInfo,
    AlgorithmsResponse,
    HealthResponse,
    SimulateRequest,
    SimulateResponse,
    SimulationResultSchema,
    WorkloadConfig,
    WorkloadGenerateResponse,
    WorkloadInfoSchema,
    WorkloadSummarySchema,
)
from .workload_builder import build_workload

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", version=API_VERSION)


@router.get("/algorithms", response_model=AlgorithmsResponse)
def list_algorithms() -> AlgorithmsResponse:
    return AlgorithmsResponse(
        algorithms=[
            AlgorithmInfo(id=policy_id, **meta) for policy_id, meta in ALGORITHM_METADATA.items()
        ]
    )


@router.post("/workloads/generate", response_model=WorkloadGenerateResponse)
def generate_workload_endpoint(config: WorkloadConfig) -> WorkloadGenerateResponse:
    try:
        workload = build_workload(config)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    summary = summarize_workload(workload)
    return WorkloadGenerateResponse(
        workload=WorkloadInfoSchema(**workload.to_dict()),
        summary=WorkloadSummarySchema(**summary.to_dict()),
    )


@router.post("/simulate", response_model=SimulateResponse)
def simulate(payload: SimulateRequest) -> SimulateResponse:
    try:
        workload = build_workload(payload.workload)
        results = run_algorithms(
            [algo.value for algo in payload.algorithms],
            capacity=payload.capacity,
            workload=workload,
            ttl=payload.ttl,
            seed=payload.seed,
            capture_trace=payload.capture_trace,
            trace_limit=payload.trace_limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    summary = summarize_workload(workload)
    return SimulateResponse(
        workload_summary=WorkloadSummarySchema(**summary.to_dict()),
        results=[
            SimulationResultSchema(**r.to_dict(include_trace=payload.capture_trace)) for r in results
        ],
    )
