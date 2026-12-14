#!/usr/bin/env python3
"""Deterministic CI/CD workload model for controlled architecture experiments.

This is a sensitivity model, not a billing oracle or a runner benchmark. See
README.md for assumptions and units. Standard library only; Python 3.10+.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

VERSION = "1.0.0"


def _number(value: Any, name: str, *, minimum: float = 0.0, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result) or result < minimum or (maximum is not None and result > maximum):
        bound = f" and at most {maximum}" if maximum is not None else ""
        raise ValueError(f"{name} must be finite, at least {minimum}{bound}")
    return result


def _integer(value: Any, name: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer of at least {minimum}")
    return value


def _validate_workload(workload: dict[str, Any]) -> None:
    if not isinstance(workload.get("id"), str) or not workload["id"]:
        raise ValueError("workload.id must be a non-empty string")
    events = workload.get("events")
    if not isinstance(events, dict) or not events:
        raise ValueError(f"workload {workload['id']}: events must be a non-empty object")
    for name, count in events.items():
        _integer(count, f"workload.events.{name}")
    _number(workload.get("failure_rate"), "workload.failure_rate", maximum=1)
    _integer(workload.get("retry_attempts"), "workload.retry_attempts")
    _number(workload.get("cancelled_fraction"), "workload.cancelled_fraction", maximum=1)
    _number(workload.get("cancelled_work_fraction"), "workload.cancelled_work_fraction", maximum=1)


def _validate_pipeline(pipeline: dict[str, Any], workload_id: str, event_names: set[str]) -> None:
    prefix = f"architecture pipeline {pipeline.get('id', '<unknown>')}"
    triggers = pipeline.get("triggers")
    if not isinstance(triggers, list) or not triggers or any(not isinstance(x, str) for x in triggers):
        raise ValueError(f"{prefix}: triggers must be a non-empty string list")
    if len(set(triggers)) != len(triggers):
        raise ValueError(f"{prefix}: triggers must be unique")
    _integer(pipeline.get("overlap_runs_suppressed", 0), f"{prefix}.overlap_runs_suppressed")
    jobs = pipeline.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise ValueError(f"{prefix}: jobs must be a non-empty list")
    ids: set[str] = set()
    for job in jobs:
        if not isinstance(job, dict) or not isinstance(job.get("id"), str) or not job["id"]:
            raise ValueError(f"{prefix}: every job needs a non-empty id")
        if job["id"] in ids:
            raise ValueError(f"{prefix}: duplicate job id {job['id']}")
        ids.add(job["id"])
        _number(job.get("minutes"), f"{prefix}.{job['id']}.minutes", minimum=0.000001)
        _integer(job.get("instances", 1), f"{prefix}.{job['id']}.instances", minimum=1)
        _number(job.get("billing_multiplier"), f"{prefix}.{job['id']}.billing_multiplier")
        _number(job.get("billing_quantum_minutes"), f"{prefix}.{job['id']}.billing_quantum_minutes")
        needs = job.get("needs", [])
        if not isinstance(needs, list) or any(not isinstance(x, str) for x in needs):
            raise ValueError(f"{prefix}.{job['id']}.needs must be a string list")
        if len(set(needs)) != len(needs):
            raise ValueError(f"{prefix}.{job['id']}.needs contains duplicates")
        runner_class = job.get("runner_class")
        if runner_class not in {"hosted", "self_hosted"}:
            raise ValueError(f"{prefix}.{job['id']}.runner_class must be hosted or self_hosted")
        if runner_class == "self_hosted":
            _number(job.get("cost_per_compute_minute"), f"{prefix}.{job['id']}.cost_per_compute_minute")
    unknown = {need for job in jobs for need in job.get("needs", []) if need not in ids}
    if unknown:
        raise ValueError(f"{prefix}: unknown dependencies: {', '.join(sorted(unknown))}")
    for trigger in triggers:
        if trigger not in event_names:
            raise ValueError(f"{prefix}: trigger {trigger!r} is missing from workload {workload_id!r}")


def _critical_path(jobs: list[dict[str, Any]]) -> float:
    by_id = {job["id"]: job for job in jobs}
    end_at: dict[str, float] = {}
    visiting: set[str] = set()

    def finish(job_id: str) -> float:
        if job_id in visiting:
            raise ValueError(f"dependency cycle includes job {job_id!r}")
        if job_id in end_at:
            return end_at[job_id]
        visiting.add(job_id)
        job = by_id[job_id]
        start = max((finish(dep) for dep in job.get("needs", [])), default=0.0)
        result = start + float(job["minutes"])
        visiting.remove(job_id)
        end_at[job_id] = result
        return result

    return max((finish(job["id"]) for job in jobs), default=0.0)


def _round_runtime(minutes: float, quantum: float) -> float:
    if quantum == 0:
        return minutes
    return math.ceil((minutes - 1e-12) / quantum) * quantum


def simulate(data: dict[str, Any]) -> dict[str, Any]:
    if data.get("schema_version") != "1.0":
        raise ValueError("schema_version must be '1.0'")
    if data.get("evidence_class") != "simulated":
        raise ValueError("evidence_class must be 'simulated'; this model does not accept measured-result claims")
    budget = _number(data.get("monthly_budget_minutes"), "monthly_budget_minutes", minimum=0.000001)
    workloads = data.get("workloads")
    architectures = data.get("architectures")
    if not isinstance(workloads, list) or not workloads:
        raise ValueError("workloads must be a non-empty list")
    if not isinstance(architectures, list) or not architectures:
        raise ValueError("architectures must be a non-empty list")
    workload_ids = [w.get("id") for w in workloads if isinstance(w, dict)]
    arch_ids = [a.get("id") for a in architectures if isinstance(a, dict)]
    if len(workload_ids) != len(workloads) or len(set(workload_ids)) != len(workload_ids):
        raise ValueError("workload entries must be objects with unique ids")
    if len(arch_ids) != len(architectures) or len(set(arch_ids)) != len(arch_ids):
        raise ValueError("architecture entries must be objects with unique ids")

    results = []
    for workload in workloads:
        _validate_workload(workload)
        for arch in architectures:
            pipelines = arch.get("pipelines")
            if not isinstance(pipelines, list) or not pipelines:
                raise ValueError(f"architecture {arch.get('id')!r} needs a non-empty pipelines list")
            billable_total = 0.0
            consumed_total = 0.0
            self_hosted_cost = 0.0
            pr_elapsed_sum = 0.0
            pr_runs_sum = 0
            pipeline_results = []
            pipeline_ids: set[str] = set()
            retry_factor = 1 + float(workload["failure_rate"]) * int(workload["retry_attempts"])
            completion_factor = (1 - float(workload["cancelled_fraction"])) + (
                float(workload["cancelled_fraction"]) * float(workload["cancelled_work_fraction"])
            )
            for pipeline in pipelines:
                if not isinstance(pipeline, dict) or not isinstance(pipeline.get("id"), str):
                    raise ValueError(f"architecture {arch.get('id')!r}: pipeline requires an id")
                if pipeline["id"] in pipeline_ids:
                    raise ValueError(f"architecture {arch.get('id')!r}: duplicate pipeline id {pipeline['id']!r}")
                pipeline_ids.add(pipeline["id"])
                _validate_pipeline(pipeline, workload["id"], set(workload["events"]))
                raw_runs = sum(int(workload["events"][event]) for event in pipeline["triggers"])
                overlap = int(pipeline.get("overlap_runs_suppressed", 0))
                if overlap > raw_runs:
                    raise ValueError(f"pipeline {pipeline['id']}: overlap_runs_suppressed exceeds triggered runs")
                runs = raw_runs - overlap
                path = _critical_path(pipeline["jobs"])
                pipeline_consumed = 0.0
                pipeline_billable = 0.0
                pipeline_runner_cost = 0.0
                for job in pipeline["jobs"]:
                    count = int(job.get("instances", 1))
                    expected_runtime_per_attempt = float(job["minutes"])
                    effective_runtime = expected_runtime_per_attempt * retry_factor * completion_factor
                    instances = runs * count
                    pipeline_consumed += effective_runtime * instances
                    rounded_billable = _round_runtime(effective_runtime, float(job["billing_quantum_minutes"]))
                    pipeline_billable += rounded_billable * float(job["billing_multiplier"]) * instances
                    if job["runner_class"] == "self_hosted":
                        pipeline_runner_cost += effective_runtime * instances * float(job["cost_per_compute_minute"])
                billable_total += pipeline_billable
                consumed_total += pipeline_consumed
                self_hosted_cost += pipeline_runner_cost
                if "pull_request" in pipeline["triggers"]:
                    pr_elapsed_sum += path * runs
                    pr_runs_sum += runs
                pipeline_results.append({
                    "id": pipeline["id"],
                    "triggered_runs_before_deduplication": raw_runs,
                    "overlap_runs_suppressed_estimate": overlap,
                    "estimated_runs": runs,
                    "critical_path_minutes_per_run": round(path, 4),
                    "estimated_computed_minutes": round(pipeline_consumed, 4),
                    "estimated_billable_minutes": round(pipeline_billable, 4),
                    "estimated_self_hosted_operating_cost": round(pipeline_runner_cost, 6),
                })
            result = {
                "workload_id": workload["id"],
                "architecture_id": arch.get("id"),
                "evidence_class": "simulated",
                "monthly_budget_minutes": budget,
                "estimated_billable_minutes": round(billable_total, 4),
                "estimated_computed_minutes": round(consumed_total, 4),
                "estimated_self_hosted_operating_cost": round(self_hosted_cost, 6),
                "developer_feedback_elapsed_minutes": round(pr_elapsed_sum / pr_runs_sum, 4) if pr_runs_sum else None,
                "developer_feedback_method": "run-count-weighted estimated job critical path; excludes queue, provisioning, approvals and observed p95",
                "budget_exceeded": billable_total > budget,
                "pipeline_results": pipeline_results,
            }
            results.append(result)
    return {
        "tool": "ci_cd_experiment_matrix",
        "version": VERSION,
        "evidence_class": "simulated",
        "budget_minutes_per_month": budget,
        "assumptions": [
            "failure_rate is the probability of one initial attempt needing up to retry_attempts extra attempts",
            "cancelled_work_fraction is the average fraction of job runtime consumed on a cancelled run",
            "billing is expected runtime rounded per job instance, then multiplied by the declared runner factor",
            "overlap_runs_suppressed is an explicit estimated count; event overlap is not inferred from timestamps",
            "critical path assumes unlimited concurrency and omits queue/provisioning/approval time",
            "self-hosted operating cost is an explicit rate times estimated compute minutes; missing rate is an input error",
        ],
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=str(Path(__file__).with_name("monthly-budget.json")), help="scenario JSON file")
    args = parser.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("top-level JSON value must be an object")
        result = simulate(data)
        json.dump(result, sys.stdout, indent=2, sort_keys=True)
        sys.stdout.write("\n")
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        json.dump({"tool": "ci_cd_experiment_matrix", "version": VERSION, "error": str(exc)}, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
