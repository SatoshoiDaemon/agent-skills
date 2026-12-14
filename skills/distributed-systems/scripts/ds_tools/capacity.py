"""Steady-state throughput, backlog, concurrency, and recovery estimates."""

from __future__ import annotations

import math
from typing import Any

from .common import integer, mapping, number


def calculate(data: dict[str, Any]) -> dict[str, Any]:
    arrival = number(data.get("arrival_rate_per_second"), "arrival_rate_per_second", minimum=0)
    concurrency = integer(data.get("concurrency"), "concurrency", minimum=1)
    service_time = number(data.get("mean_service_time_seconds"), "mean_service_time_seconds", minimum=0, allow_zero=False)
    backlog = number(data.get("backlog_messages", 0), "backlog_messages", minimum=0)
    outage = number(data.get("outage_duration_seconds", 0), "outage_duration_seconds", minimum=0)
    target = number(data.get("target_utilization", 0.7), "target_utilization", minimum=0.01, maximum=1)
    recovery_capacity = data.get("recovery_capacity_per_second")
    if recovery_capacity is None:
        recovery_capacity = concurrency / service_time
    else:
        recovery_capacity = number(recovery_capacity, "recovery_capacity_per_second", minimum=0)
    during_outage = number(data.get("outage_service_capacity_per_second", 0), "outage_service_capacity_per_second", minimum=0)
    outage_backlog = max(0.0, backlog + (arrival - during_outage) * outage)
    net_drain = recovery_capacity - arrival
    drain_seconds = outage_backlog / net_drain if net_drain > 0 else (0.0 if outage_backlog == 0 else None)
    steady_capacity = concurrency / service_time
    utilization = arrival / steady_capacity
    needed_concurrency = math.ceil(arrival * service_time / target)
    max_backlog = data.get("max_backlog_messages")
    saturation_seconds = None
    if max_backlog is not None:
        limit = number(max_backlog, "max_backlog_messages", minimum=0)
        growth = arrival - steady_capacity
        if growth > 0:
            saturation_seconds = max(0.0, limit - backlog) / growth
    bytes_per_message = data.get("bytes_per_message")
    memory_estimate = None
    if bytes_per_message is not None:
        bytes_per_message = number(bytes_per_message, "bytes_per_message", minimum=0)
        memory_estimate = outage_backlog * bytes_per_message
    return {
        "arrival_rate_per_second": arrival,
        "steady_service_capacity_per_second": steady_capacity,
        "utilization": utilization,
        "steady_state_stable_under_inputs": arrival < steady_capacity,
        "recommended_concurrency_for_target_utilization": needed_concurrency,
        "backlog_at_outage_end": outage_backlog,
        "recovery_capacity_per_second": recovery_capacity,
        "net_drain_rate_per_second": net_drain,
        "estimated_drain_seconds": drain_seconds,
        "time_to_configured_backlog_limit_seconds": saturation_seconds,
        "estimated_backlog_payload_bytes": memory_estimate,
        "limitations": ["Uses average service time and fluid queue arithmetic; it omits variance, burstiness, tail latency, batching, dependencies, retries, and resource contention.", "A null drain estimate means recovery capacity is no greater than continuing arrival rate, so this model does not predict backlog clearance.", "Concurrency is not a universal throughput control; validate with workload-specific measurements and failure tests."],
    }
