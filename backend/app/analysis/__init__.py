"""Deterministic Cache Advisor: picks a policy from real simulation output.

No fabricated estimates — every number in a Recommendation comes from
actually running each policy against the workload (app.simulation) or
from counting the workload's own keys (app.workloads.stats).
"""
from .advisor import Recommendation, analyze_workload

__all__ = ["Recommendation", "analyze_workload"]
