"""Monthly compute estimates and the strict 2,000-minute budget gate."""

from __future__ import annotations

import math
import re
from typing import Any

from .analyze import _workflow_graph, validate_pipeline
from .common import add, arr, buckets, number, obj, text

DEFAULT_AUTHORIZED_BUDGET = 2000.0
DEFAULT_UNEXPECTED_RESERVE = 0.10


def _resolve(workflows: list[dict[str, Any]], target: str) -> dict[str, Any] | None:
    normalized = target.replace("\\", "/").removesuffix(".yml").removesuffix(".yaml")
    candidates = [wf for wf in workflows if wf["id"] == normalized or wf["id"].endswith(normalized)]
    if len(candidates) == 1:
        return candidates[0]
    basename = normalized.split("/")[-1]
    candidates = [wf for wf in workflows if wf["id"].split("/")[-1] == basename]
    return candidates[0] if len(candidates) == 1 else None


def _selected_jobs(workflow: dict[str, Any], selected: list[str] | None) -> set[str]:
    by_id = {job["id"]: job for job in workflow["jobs"]}
    if selected is None:
        return set(by_id)
    if not isinstance(selected, list) or not all(isinstance(item, str) for item in selected):
        raise ValueError(f"workload jobs for {workflow['id']} must be an array of job ids")
    missing = sorted(set(selected) - set(by_id))
    if missing:
        raise ValueError(f"workload selects missing job(s) in {workflow['id']}: {', '.join(missing)}")
    if set(selected) != set(by_id):
        raise ValueError(f"budget scope for {workflow['id']} cannot omit jobs; model conditional jobs as explicit workflows/events or include the full DAG")
    result = set(selected)
    pending = list(selected)
    while pending:
        job = by_id[pending.pop()]
        for dependency in job.get("needs", []):
            if dependency not in by_id:
                raise ValueError(f"job {workflow['id']}.{job['id']} needs unknown job {dependency}")
            if dependency not in result:
                result.add(dependency)
                pending.append(dependency)
    return result


def _one_run(workflow: dict[str, Any], workflows: list[dict[str, Any]], selected: list[str] | None,
             cancelled_runtime_fraction: float, stack: tuple[str, ...] = ()) -> dict[str, Any]:
    if workflow["id"] in stack:
        return {"complete": False, "consumed": None, "provider_billable": None,
                "cancelled_consumed": None, "cancelled_provider_billable": None,
                "self_hosted_by_pool": {}, "self_hosted_cancelled_by_pool": {},
                "latency": None, "unknown": [f"reusable workflow cycle at {workflow['id']}"]}
    stack = (*stack, workflow["id"])
    jobs = {job["id"]: job for job in workflow["jobs"]}
    graph = _workflow_graph(workflow)
    chosen = _selected_jobs(workflow, selected)
    unknown: list[str] = []
    totals = {"consumed": 0.0, "provider_billable": 0.0,
              "cancelled_consumed": 0.0, "cancelled_provider_billable": 0.0}
    self_hosted_by_pool: dict[str, float] = {}
    self_hosted_cancelled_by_pool: dict[str, float] = {}
    job_latency: dict[str, float] = {}
    parents: dict[str, list[str]] = {}
    complete = graph["valid_dag"]
    if not graph["valid_dag"]:
        unknown.append(f"invalid job graph in {workflow['id']}")
    for job_id in graph["topological_order"] or []:
        if job_id not in chosen:
            continue
        job = jobs[job_id]
        dependencies = [dep for dep in job.get("needs", []) if dep in chosen]
        parents[job_id] = dependencies
        if job.get("calls_remote_workflow"):
            complete = False
            unknown.append(f"remote reusable workflow duration is unknown: {workflow['id']}.{job_id}")
            job_latency[job_id] = 0.0
            continue
        if job.get("calls_workflow"):
            child = _resolve(workflows, job["calls_workflow"])
            if child is None:
                complete = False
                unknown.append(f"local reusable workflow is unresolved or ambiguous: {job['calls_workflow']}")
                job_latency[job_id] = 0.0
                continue
            child_result = _one_run(child, workflows, None, cancelled_runtime_fraction, stack)
            if not child_result["complete"]:
                complete = False
                unknown.extend(child_result["unknown"])
            for key in totals:
                if child_result[key] is not None:
                    multiplier = job.get("matrix", {}).get("count", 1)
                    if multiplier is None:
                        complete = False
                        unknown.append(f"reusable workflow matrix cardinality is unknown: {workflow['id']}.{job_id}")
                    else:
                        totals[key] += child_result[key] * int(multiplier)
            for pool, minutes in child_result["self_hosted_by_pool"].items():
                multiplier = job.get("matrix", {}).get("count", 1)
                if multiplier is not None:
                    self_hosted_by_pool[pool] = self_hosted_by_pool.get(pool, 0.0) + minutes * int(multiplier)
            for pool, minutes in child_result["self_hosted_cancelled_by_pool"].items():
                multiplier = job.get("matrix", {}).get("count", 1)
                if multiplier is not None:
                    self_hosted_cancelled_by_pool[pool] = self_hosted_cancelled_by_pool.get(pool, 0.0) + minutes * int(multiplier)
            multiplier = job.get("matrix", {}).get("count", 1)
            parallel = job.get("matrix", {}).get("max_parallel")
            if multiplier is None:
                job_latency[job_id] = child_result["latency"] or 0.0
            elif isinstance(parallel, int) and parallel > 0:
                job_latency[job_id] = (child_result["latency"] or 0.0) * ((int(multiplier) + parallel - 1) // parallel)
            else:
                job_latency[job_id] = child_result["latency"] or 0.0
            continue
        duration = job.get("duration_min")
        matrix_count = job.get("matrix", {}).get("count", 1)
        if duration is None:
            complete = False
            unknown.append(f"job duration missing: {workflow['id']}.{job_id}")
            job_latency[job_id] = 0.0
            continue
        if matrix_count is None:
            complete = False
            unknown.append(f"matrix cardinality missing: {workflow['id']}.{job_id}")
            job_latency[job_id] = float(duration)
            continue
        runner = job.get("runs_on", {})
        kind = runner.get("kind", "unknown")
        billing = runner.get("billing_multiplier")
        if kind == "self-hosted":
            # Self-hosted usage is excluded from provider billing and reported via consumed
            # compute minutes and the separate per-pool operating-cost model.
            if billing is None:
                billing = 0.0
        elif kind == "hosted":
            if billing is None:
                label = str(runner.get("label", "")).lower()
                special_size = re.search(r"(?:large|xlarge|arm|aarch64|\d+[- ]?core)", label)
                if special_size:
                    billing = None
                elif label == "linux" or re.search(r"ubuntu-(?:latest|\d{2}\.\d{2})\b", label):
                    billing = 1.0
                elif re.search(r"windows-(?:latest|20\d{2})\b", label):
                    billing = 2.0
                elif re.search(r"macos-(?:latest|\d{2})\b", label):
                    billing = 10.0
                else:
                    billing = None
                if billing is None:
                    complete = False
                    unknown.append(f"hosted-runner multiplier unknown: {workflow['id']}.{job_id}")
                    job_latency[job_id] = float(duration)
                    continue
                unknown.append(f"assumed standard GitHub hosted multiplier {billing:g} for runner: {workflow['id']}.{job_id}")
        else:
            complete = False
            unknown.append(f"runner kind unknown: {workflow['id']}.{job_id}")
            job_latency[job_id] = float(duration)
            continue
        work = float(duration) * int(matrix_count)
        totals["consumed"] += work
        cancelled_work = float(duration) * cancelled_runtime_fraction * int(matrix_count)
        totals["cancelled_consumed"] += cancelled_work
        if kind == "hosted":
            quantum = number(runner.get("billing_quantum_min", 1.0), f"{workflow['id']}.{job_id}.billing_quantum_min", minimum=0.01)
            rounded_each = math.ceil(float(duration) / quantum - 1e-12) * quantum
            provider_charge = rounded_each * int(matrix_count) * float(billing)
            totals["provider_billable"] += provider_charge
            cancelled_charge = (math.ceil(float(duration) * cancelled_runtime_fraction / quantum - 1e-12) * quantum
                                * int(matrix_count) * float(billing)) if cancelled_runtime_fraction > 0 else 0.0
            totals["cancelled_provider_billable"] += cancelled_charge
        else:
            totals["provider_billable"] += work * float(billing)
            totals["cancelled_provider_billable"] += cancelled_work * float(billing)
            pool = str(runner.get("pool_id") or runner.get("label") or "self-hosted-default")
            self_hosted_by_pool[pool] = self_hosted_by_pool.get(pool, 0.0) + work
            self_hosted_cancelled_by_pool[pool] = self_hosted_cancelled_by_pool.get(pool, 0.0) + cancelled_work
        parallel = job.get("matrix", {}).get("max_parallel")
        if job.get("matrix", {}).get("max_parallel_dynamic"):
            unknown.append(f"matrix max-parallel is dynamic; developer wait is a lower bound: {workflow['id']}.{job_id}")
        if isinstance(parallel, int) and not isinstance(parallel, bool) and parallel > 0:
            job_latency[job_id] = float(duration) * ((int(matrix_count) + parallel - 1) // parallel)
        else:
            # Matrix children normally run concurrently; this is a lower-bound wall time.
            job_latency[job_id] = float(duration)
    latency = None
    if graph["valid_dag"]:
        end_times: dict[str, float] = {}
        for job_id in graph["topological_order"] or []:
            if job_id not in chosen:
                continue
            end_times[job_id] = max((end_times[parent] for parent in parents.get(job_id, []) if parent in end_times), default=0.0) + job_latency.get(job_id, 0.0)
        latency = max(end_times.values(), default=0.0)
    return {"complete": complete, **totals, "self_hosted_by_pool": self_hosted_by_pool,
            "self_hosted_cancelled_by_pool": self_hosted_cancelled_by_pool,
            "latency": latency, "unknown": sorted(set(unknown))}


def estimate(configuration: Any) -> dict[str, Any]:
    config = obj(configuration, "input")
    pipeline = validate_pipeline(config.get("pipeline"))
    workloads = arr(config.get("workloads"), "workloads")
    measurement_status = config.get("measurement_status", "estimated")
    if measurement_status not in {"measured", "estimated", "simulated"}:
        raise ValueError("measurement_status must be measured, estimated, or simulated")
    authorized = number(config.get("authorized_budget_minutes", DEFAULT_AUTHORIZED_BUDGET),
                        "authorized_budget_minutes", minimum=0.01)
    if authorized > DEFAULT_AUTHORIZED_BUDGET and config.get("budget_exception_authorized") is not True:
        raise ValueError("authorized budget above 2000 minutes requires budget_exception_authorized: true")
    reserve = number(config.get("unexpected_reserve_fraction", DEFAULT_UNEXPECTED_RESERVE),
                     "unexpected_reserve_fraction", maximum=10.0)
    workflows = pipeline["workflows"]
    by_id = {wf["id"]: wf for wf in workflows}
    bag = buckets()
    inventory_complete = config.get("workflow_inventory_complete") is True
    if not inventory_complete:
        add(bag, "insufficient_information", "workflow_inventory_incomplete",
            "The monthly budget cannot pass until the input explicitly asserts that every workflow and external caller in scope is represented.")
    projections = []
    total = {"consumed_minutes": 0.0, "provider_billable_minutes": 0.0,
             "developer_wait_minutes": 0.0}
    self_hosted_by_pool: dict[str, float] = {}
    complete = bool(workloads) and inventory_complete
    developer_wait_complete = True
    if not workloads:
        add(bag, "insufficient_information", "monthly_workloads_missing",
            "No monthly event frequencies were supplied; an empty workload list cannot be treated as zero usage.")
    workload_events: set[tuple[str, str]] = set()
    for index, raw in enumerate(workloads):
        workload = obj(raw, f"workloads[{index}]")
        wid = text(workload.get("workflow"), f"workloads[{index}].workflow")
        if wid not in by_id:
            raise ValueError(f"workload references unknown workflow {wid}")
        trigger = text(workload.get("trigger"), f"workloads[{index}].trigger")
        known_events = {item.get("event") for item in by_id[wid].get("triggers", [])}
        if trigger not in known_events:
            raise ValueError(f"workload trigger {trigger!r} is not declared by workflow {wid}")
        workload_events.add((wid, trigger))
    called_workflows = set()
    for caller in workflows:
        for job in caller["jobs"]:
            if job.get("calls_workflow"):
                target = _resolve(workflows, job["calls_workflow"])
                if target:
                    called_workflows.add(target["id"])
    for workflow in workflows:
        triggers = workflow.get("triggers", [])
        if not triggers:
            complete = False
            add(bag, "insufficient_information", "workflow_triggers_missing",
                "Workflow has no declared trigger events to attach monthly frequency assumptions to.", workflow=workflow["id"])
        for trigger in triggers:
            event = trigger.get("event")
            if event == "workflow_call" and workflow["id"] in called_workflows:
                continue
            if (workflow["id"], event) not in workload_events:
                complete = False
                add(bag, "insufficient_information", "workflow_event_frequency_missing",
                    "A triggered workflow event has no monthly workload row; scheduled audits, manual deployments, and other events cannot be omitted.",
                    workflow=workflow["id"], trigger=event)
    for index, raw in enumerate(workloads):
        workload = obj(raw, f"workloads[{index}]")
        workload_id = text(workload.get("id"), f"workloads[{index}].id")
        workflow_id = text(workload.get("workflow"), f"workloads[{index}].workflow")
        if workflow_id not in by_id:
            raise ValueError(f"workload {workload_id} references unknown workflow {workflow_id}")
        events = number(workload.get("events_per_month"), f"workload {workload_id}.events_per_month")
        assumption_fields = ("attempt_multiplier", "cancelled_fraction", "cancelled_runtime_fraction")
        for field in assumption_fields:
            if field not in workload:
                complete = False
                add(bag, "insufficient_information", "retry_cancel_assumption_missing",
                    f"Workload assumption {field} is missing; the budget gate cannot treat retries or cancellations as zero.",
                    workload=workload_id, field=field)
        attempts = number(workload.get("attempt_multiplier", 1.0), f"workload {workload_id}.attempt_multiplier", minimum=1.0)
        cancelled_fraction = number(workload.get("cancelled_fraction", 0.0), f"workload {workload_id}.cancelled_fraction", maximum=1.0)
        cancelled_runtime = number(workload.get("cancelled_runtime_fraction", 0.0), f"workload {workload_id}.cancelled_runtime_fraction", maximum=1.0)
        full_attempts = attempts * (1.0 - cancelled_fraction)
        cancelled_attempts = attempts * cancelled_fraction
        queue_wait_value = workload.get("queue_wait_min")
        queue_wait = number(queue_wait_value, f"workload {workload_id}.queue_wait_min") if queue_wait_value is not None else None
        if queue_wait is None:
            developer_wait_complete = False
            add(bag, "insufficient_information", "queue_wait_unknown",
                "Queue/provisioning/retry wait was not supplied; developer-perceived time is unavailable, though this does not change compute billing.",
                workload=workload_id)
        per_run = _one_run(by_id[workflow_id], workflows, workload.get("jobs"), cancelled_runtime)
        if not per_run["complete"]:
            complete = False
        if per_run["unknown"]:
            for reason in per_run["unknown"]:
                add(bag, "insufficient_information", "estimate_assumption_or_gap", reason, workload=workload_id)
        def projected(full_key: str, cancelled_key: str) -> float | None:
            full = per_run[full_key]
            cancelled = per_run[cancelled_key]
            if full is None or cancelled is None:
                return None
            return events * (full * full_attempts + cancelled * cancelled_attempts)

        values = {
            "consumed_minutes": projected("consumed", "cancelled_consumed"),
            "provider_billable_minutes": projected("provider_billable", "cancelled_provider_billable"),
        }
        if per_run["latency"] is not None and queue_wait is not None:
            latency_work = per_run["latency"] * (full_attempts + cancelled_attempts * cancelled_runtime)
            values["developer_wait_per_event_min"] = latency_work + queue_wait
            values["developer_wait_minutes"] = (latency_work + queue_wait) * events
            total["developer_wait_minutes"] += values["developer_wait_minutes"]
        else:
            values["developer_wait_per_event_min"] = None
            values["developer_wait_minutes"] = None
        for key in ("consumed_minutes", "provider_billable_minutes"):
            if values[key] is not None:
                total[key] += values[key]
        for pool, minutes in per_run["self_hosted_by_pool"].items():
            cancelled_minutes = per_run["self_hosted_cancelled_by_pool"].get(pool, 0.0)
            expected = events * (minutes * full_attempts + cancelled_minutes * cancelled_attempts)
            self_hosted_by_pool[pool] = self_hosted_by_pool.get(pool, 0.0) + expected
        projections.append({"id": workload_id, "workflow": workflow_id, "events_per_month": events,
                            "full_attempts_per_event": full_attempts,
                            "cancelled_attempts_per_event": cancelled_attempts,
                            "cancelled_runtime_fraction_per_job": cancelled_runtime,
                            "per_run": per_run, **values})
    if not developer_wait_complete:
        total["developer_wait_minutes"] = None
    reserved = {key: (total[key] * reserve) for key in ("consumed_minutes", "provider_billable_minutes")}
    projected = {key: total[key] + reserved[key] for key in reserved}
    cost_config = obj(config.get("self_hosted_costs", {}), "self_hosted_costs")
    hosted_rate = config.get("provider_usd_per_billable_minute")
    if hosted_rate is not None:
        hosted_rate = number(hosted_rate, "provider_usd_per_billable_minute")
    monthly_hosted_cost = projected["provider_billable_minutes"] * hosted_rate if hosted_rate is not None else None
    pool_costs = []
    self_hosted_cost_complete = True
    for pool, minutes in sorted(self_hosted_by_pool.items()):
        details = cost_config.get(pool)
        if not isinstance(details, dict) or details.get("usd_per_compute_hour") is None:
            self_hosted_cost_complete = False
            pool_costs.append({"pool_id": pool, "consumed_minutes_before_reserve": minutes,
                               "monthly_variable_cost_usd": None, "monthly_fixed_cost_usd": None, "status": "insufficient_information"})
            continue
        hourly = number(details["usd_per_compute_hour"], f"self_hosted_costs.{pool}.usd_per_compute_hour")
        if "monthly_fixed_cost_usd" in details:
            fixed = number(details["monthly_fixed_cost_usd"], f"self_hosted_costs.{pool}.monthly_fixed_cost_usd")
        elif "maintenance_hours_per_month" in details and "maintenance_usd_per_hour" in details:
            fixed = number(details["maintenance_hours_per_month"], f"self_hosted_costs.{pool}.maintenance_hours_per_month") * number(details["maintenance_usd_per_hour"], f"self_hosted_costs.{pool}.maintenance_usd_per_hour")
        else:
            self_hosted_cost_complete = False
            pool_costs.append({"pool_id": pool, "consumed_minutes_before_reserve": minutes,
                               "monthly_variable_cost_usd": None, "monthly_fixed_cost_usd": None, "status": "insufficient_information"})
            continue
        monthly = (minutes * (1 + reserve) / 60.0) * hourly + fixed
        pool_costs.append({"pool_id": pool, "consumed_minutes_before_reserve": minutes,
                           "usd_per_compute_hour": hourly, "monthly_variable_cost_usd": round(minutes * (1 + reserve) / 60.0 * hourly, 2),
                           "monthly_fixed_cost_usd": fixed, "monthly_total_cost_usd": round(monthly, 2), "status": "estimated"})
    if self_hosted_by_pool and not self_hosted_cost_complete:
        complete = False
        add(bag, "insufficient_information", "self_hosted_operating_cost_unknown",
            "Self-hosted compute is visible in consumed minutes, but one or more runner pools lack compute or maintenance cost inputs; the overall estimate cannot pass.",
            pools=[item["pool_id"] for item in pool_costs if item["status"] == "insufficient_information"])
    if hosted_rate is None:
        add(bag, "insufficient_information", "provider_currency_cost_unknown",
            "Provider billable minutes are estimated, but no currency rate was supplied; dollar cost is not treated as zero.")
    self_hosted_total = sum(item.get("monthly_total_cost_usd", 0) for item in pool_costs if item["status"] == "estimated") if self_hosted_cost_complete else None
    gate = "fail" if projected["provider_billable_minutes"] > authorized else "incomplete" if not complete else "pass"
    if gate == "fail":
        add(bag, "confirmed_violation", "monthly_budget_exceeded",
            "Projected provider-billable CI/CD minutes exceed the authorized monthly cap.",
            projected_minutes=round(projected["provider_billable_minutes"], 2),
            authorized_minutes=authorized)
    elif gate == "incomplete":
        add(bag, "insufficient_information", "budget_gate_incomplete",
            "The estimate has unknown durations, matrix sizes, trigger frequencies, reusable-workflow costs, self-hosted TCO, or invalid job graphs; it cannot pass the budget gate.")
    return {
        "tool": "estimate",
        "schema_version": "1.0",
        "provider": pipeline["provider"],
        "budget": {"authorized_budget_minutes": authorized, "default_budget_minutes": DEFAULT_AUTHORIZED_BUDGET,
                   "unexpected_reserve_fraction": reserve, "gate": gate,
                   "gate_basis": "provider_billable_minutes",
                   "self_hosted_policy": "Self-hosted compute is excluded from provider billable minutes, remains in consumed_minutes, and requires explicit operating and maintenance costs for a complete gate."},
        "totals_before_reserve": total,
        "reserve_minutes": reserved,
        "projected_after_reserve": projected,
        "workloads": projections,
        "self_hosted_usage": {"consumed_minutes_by_pool": self_hosted_by_pool,
                              "costs": pool_costs,
                              "monthly_total_cost_usd": self_hosted_total,
                              "note": "A self-hosted pool's provider bill may be zero; its compute and maintenance costs are separate and required for a complete TCO estimate."},
        "provider_currency_cost": {"usd_per_billable_minute": hosted_rate,
                                    "monthly_estimate_usd": round(monthly_hosted_cost, 2) if monthly_hosted_cost is not None else None,
                                    "status": "estimated" if monthly_hosted_cost is not None else "insufficient_information"},
        "diagnostics": bag,
        "measurement_status": measurement_status,
        "notes": [
            "Monthly event counts, job durations, retries, cancellation runtime, and runner multipliers are assumptions unless supported by supplied measurements.",
            "provider_billable_minutes and consumed_minutes are distinct. Self-hosted compute appears in consumed_minutes but not provider billable minutes; operating cost inputs are required when such work is present.",
            "Cancelled attempts use partial per-job runtime and per-job billing rounding; their share and runtime fraction must be explicit.",
            "Developer wait is the critical path over expected full and cancelled attempts plus supplied queue/provisioning/retry wait. Missing queue wait yields null developer-wait totals.",
            "The default 10% reserve is applied after workload projection. Run count/cost includes reusable local workflows when resolvable.",
        ],
    }


def compare(baseline: Any, candidate: Any) -> dict[str, Any]:
    left = estimate(baseline)
    right = estimate(candidate)
    metrics = ["consumed_minutes", "provider_billable_minutes"]
    delta = {}
    for metric in metrics:
        before = left["projected_after_reserve"][metric]
        after = right["projected_after_reserve"][metric]
        delta[metric] = {"baseline": before, "candidate": after, "absolute": after - before,
                         "percent": (after - before) / before * 100 if before else None}
    return {"tool": "compare", "schema_version": "1.0", "baseline": left, "candidate": right,
            "projected_delta": delta, "candidate_budget_gate": right["budget"]["gate"],
            "measurement_status": "estimated"}

