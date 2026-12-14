"""Compare finite workflow-run samples without projecting them as monthly usage."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

from .common import arr, number, obj, text


def _side(value: Any, label: str) -> dict[str, Any]:
    data = obj(value, label)
    evidence = data.get("measurement_status")
    if evidence not in {"measured", "estimated", "simulated"}:
        raise ValueError(f"{label}.measurement_status must be measured, estimated, or simulated")
    runs = arr(data.get("runs"), f"{label}.runs")
    if not runs:
        raise ValueError(f"{label}.runs must contain at least one run")
    normalized = []
    for index, raw in enumerate(runs):
        run = obj(raw, f"{label}.runs[{index}]")
        run_id = text(run.get("id"), f"{label}.runs[{index}].id")
        row = {"id": run_id}
        for key in ("consumed_minutes", "provider_billable_minutes", "developer_wait_min"):
            row[key] = number(run.get(key), f"{label}.runs[{index}].{key}")
        jobs = []
        for ji, raw_job in enumerate(arr(run.get("jobs", []), f"{label}.runs[{index}].jobs")):
            item = obj(raw_job, f"{label}.runs[{index}].jobs[{ji}]")
            jobs.append({
                "id": text(item.get("id"), f"{label}.runs[{index}].jobs[{ji}].id"),
                "consumed_minutes": number(item.get("consumed_minutes"), "job.consumed_minutes"),
                "provider_billable_minutes": number(item.get("provider_billable_minutes"), "job.provider_billable_minutes"),
            })
        row["jobs"] = jobs
        normalized.append(row)
    totals = {key: sum(run[key] for run in normalized) for key in ("consumed_minutes", "provider_billable_minutes", "developer_wait_min")}
    means = {key: value / len(normalized) for key, value in totals.items()}
    waits = sorted(run["developer_wait_min"] for run in normalized)

    def nearest_rank(p: float) -> float:
        return waits[max(0, min(len(waits) - 1, math.ceil(len(waits) * p) - 1))]

    per_job: dict[str, dict[str, float]] = defaultdict(lambda: {"runs": 0.0, "consumed_minutes": 0.0, "provider_billable_minutes": 0.0})
    for run in normalized:
        for job in run["jobs"]:
            bucket = per_job[job["id"]]
            bucket["runs"] += 1
            bucket["consumed_minutes"] += job["consumed_minutes"]
            bucket["provider_billable_minutes"] += job["provider_billable_minutes"]
    sample_days = data.get("sample_window_days")
    if sample_days is not None:
        sample_days = number(sample_days, f"{label}.sample_window_days", minimum=0.01)
    return {"measurement_status": evidence, "sample_run_count": len(normalized), "sample_totals": totals,
            "per_run_means": means, "developer_wait_percentiles_min": {"p50": nearest_rank(.50), "p95": nearest_rank(.95)},
            "per_job": dict(sorted(per_job.items())), "sample_window_days": sample_days}


def _delta(before: float, after: float) -> dict[str, float | None]:
    return {"baseline": before, "candidate": after, "absolute": after - before,
            "percent": (after - before) / before * 100 if before else None}


def compare(configuration: Any) -> dict[str, Any]:
    config = obj(configuration, "input")
    baseline = _side(config.get("baseline"), "baseline")
    candidate = _side(config.get("candidate"), "candidate")
    return {
        "tool": "compare-runs",
        "schema_version": "1.0",
        "baseline": baseline,
        "candidate": candidate,
        "delta_per_run_mean": {key: _delta(baseline["per_run_means"][key], candidate["per_run_means"][key])
                               for key in baseline["per_run_means"]},
        "evidence_status": {"baseline": baseline["measurement_status"], "candidate": candidate["measurement_status"]},
        "notes": [
            "Results describe supplied samples only; no monthly projection or causal claim is made.",
            "Evidence status is caller-declared and is not independently verified.",
            "Developer wait percentiles use the nearest-rank method over run-level values.",
        ],
    }

