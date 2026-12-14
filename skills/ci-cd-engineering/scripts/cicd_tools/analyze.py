"""Provider-neutral analysis over the normalized pipeline representation."""

from __future__ import annotations

import fnmatch
import math
from collections import defaultdict, deque
from typing import Any

from .common import add, arr, buckets, number, obj, text

SUPPORTED_PROVIDER = "github-actions"


def validate_pipeline(pipeline: Any) -> dict[str, Any]:
    root = obj(pipeline, "pipeline")
    if root.get("schema_version") != "1.0":
        raise ValueError("pipeline.schema_version must be '1.0'")
    provider = text(root.get("provider"), "pipeline.provider")
    if provider != "github-actions":
        raise ValueError(f"no adapter or provider capability is implemented for {provider!r}")
    workflows = arr(root.get("workflows"), "pipeline.workflows")
    ids: set[str] = set()
    for wi, workflow in enumerate(workflows):
        workflow = obj(workflow, f"pipeline.workflows[{wi}]")
        wid = text(workflow.get("id"), f"pipeline.workflows[{wi}].id")
        if wid in ids:
            raise ValueError(f"duplicate workflow id: {wid}")
        ids.add(wid)
        job_ids: set[str] = set()
        for ji, job in enumerate(arr(workflow.get("jobs"), f"workflow {wid}.jobs")):
            job = obj(job, f"workflow {wid}.jobs[{ji}]")
            jid = text(job.get("id"), f"workflow {wid}.jobs[{ji}].id")
            if jid in job_ids:
                raise ValueError(f"duplicate job id {jid!r} in workflow {wid}")
            job_ids.add(jid)
            if job.get("duration_min") is not None:
                number(job["duration_min"], f"{wid}.{jid}.duration_min")
            needs = job.get("needs", [])
            if not isinstance(needs, list) or not all(isinstance(item, str) for item in needs):
                raise ValueError(f"{wid}.{jid}.needs must be an array of job ids")
            matrix = obj(job.get("matrix", {"count": 1}), f"{wid}.{jid}.matrix")
            if matrix.get("count") is not None:
                count = number(matrix["count"], f"{wid}.{jid}.matrix.count", minimum=1)
                if not count.is_integer():
                    raise ValueError(f"{wid}.{jid}.matrix.count must be an integer")
            if matrix.get("max_parallel") is not None:
                parallel = number(matrix["max_parallel"], f"{wid}.{jid}.matrix.max_parallel", minimum=1)
                if not parallel.is_integer():
                    raise ValueError(f"{wid}.{jid}.matrix.max_parallel must be an integer")
            runner = obj(job.get("runs_on", {}), f"{wid}.{jid}.runs_on")
            kind = runner.get("kind", "unknown")
            if kind not in {"hosted", "self-hosted", "unknown"}:
                raise ValueError(f"{wid}.{jid}.runs_on.kind must be hosted, self-hosted, or unknown")
            multiplier = runner.get("billing_multiplier")
            if multiplier is not None:
                number(multiplier, f"{wid}.{jid}.runs_on.billing_multiplier")
                if kind == "self-hosted" and float(multiplier) != 0.0:
                    raise ValueError(f"{wid}.{jid}.runs_on.billing_multiplier must be 0 for GitHub Actions self-hosted runners; model infrastructure cost under self_hosted_costs")
    return root


def _workflow_graph(workflow: dict[str, Any]) -> dict[str, Any]:
    jobs = {job["id"]: job for job in workflow["jobs"]}
    errors: list[dict[str, str]] = []
    children: dict[str, list[str]] = defaultdict(list)
    indegree = {job_id: 0 for job_id in jobs}
    for job_id, job in jobs.items():
        for dependency in job.get("needs", []):
            if dependency not in jobs:
                errors.append({"job": job_id, "dependency": dependency, "kind": "missing_dependency"})
                continue
            children[dependency].append(job_id)
            indegree[job_id] += 1
    queue = deque(sorted(job_id for job_id, degree in indegree.items() if degree == 0))
    order: list[str] = []
    while queue:
        job_id = queue.popleft()
        order.append(job_id)
        for child in sorted(children[job_id]):
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    cycle = len(order) != len(jobs)
    if cycle:
        errors.append({"kind": "cycle", "jobs": sorted(job_id for job_id, degree in indegree.items() if degree > 0)})
    longest: dict[str, float] = {}
    predecessor: dict[str, str | None] = {}
    complete = True
    for job_id in order:
        job = jobs[job_id]
        duration = job.get("duration_min")
        matrix = job.get("matrix", {})
        if duration is None:
            complete = False
            duration = 0.0
        count = matrix.get("count", 1)
        parallel = matrix.get("max_parallel")
        if count is None or matrix.get("max_parallel_dynamic"):
            complete = False
        elif isinstance(parallel, int) and not isinstance(parallel, bool) and parallel > 0:
            duration = float(duration) * math.ceil(count / parallel)
        deps = [dep for dep in job.get("needs", []) if dep in longest]
        parent = max(deps, key=lambda dep: longest[dep], default=None)
        longest[job_id] = (longest[parent] if parent else 0.0) + float(duration)
        predecessor[job_id] = parent
    end = max(longest, key=longest.get, default=None)
    path = []
    while end is not None:
        path.append(end)
        end = predecessor[end]
    path.reverse()
    bottlenecks = []
    for job_id, job in jobs.items():
        duration = job.get("duration_min")
        count = job.get("matrix", {}).get("count", 1)
        bottlenecks.append({"job": job_id,
                            "consumed_minutes_lower_bound": duration * count if duration is not None and count is not None else None,
                            "duration_min_per_instance": duration,
                            "matrix_instances": count,
                            "on_critical_path": job_id in path})
    bottlenecks.sort(key=lambda row: row["consumed_minutes_lower_bound"] if row["consumed_minutes_lower_bound"] is not None else -1, reverse=True)
    return {
        "workflow": workflow["id"],
        "jobs": list(jobs),
        "edges": [{"from": dep, "to": job["id"]} for job in workflow["jobs"] for dep in job.get("needs", [])],
        "topological_order": order if not cycle else None,
        "valid_dag": not cycle and not errors,
        "dependency_errors": errors,
            "critical_path": {"jobs": path, "minutes_lower_bound": longest.get(max(longest, key=longest.get), 0.0) if longest else 0.0,
                          "complete": complete and not errors},
        "bottlenecks": bottlenecks,
        "job_count": len(jobs),
    }


def _trigger_issues(workflows: list[dict[str, Any]], bag: dict[str, list[dict[str, Any]]]) -> None:
    entries = []
    for workflow in workflows:
        for trigger in workflow.get("triggers", []):
            entries.append((workflow["id"], trigger))
    for index, (left_id, left) in enumerate(entries):
        for right_id, right in entries[index + 1:]:
            if left["event"] != right["event"]:
                continue
            if left_id == right_id and left == right:
                continue
            left_branches, right_branches = left.get("branches"), right.get("branches")
            if left_branches and right_branches:
                literals = all(isinstance(pattern, str) and not any(token in pattern for token in "*?[]!${}")
                              for pattern in [*left_branches, *right_branches])
                if literals and not set(left_branches).intersection(right_branches):
                    continue
                if not any(a == b or a == "**" or b == "**" for a in left_branches for b in right_branches):
                    add(bag, "insufficient_information", "branch_trigger_overlap_unknown",
                        "Branch patterns are too complex for a static overlap conclusion.",
                        workflows=[left_id, right_id], event=left["event"], branches=[left_branches, right_branches])
                    continue
            left_paths, right_paths = left.get("paths"), right.get("paths")
            left_ignore, right_ignore = left.get("paths_ignore"), right.get("paths_ignore")
            if left_paths and right_paths:
                literals = all(isinstance(pattern, str) and not any(token in pattern for token in "*?[]!${}")
                              for pattern in [*left_paths, *right_paths])
                if literals and not set(left_paths).intersection(right_paths):
                    continue
                if any(a == b or a == "**" or b == "**" for a in left_paths for b in right_paths):
                    pass
                else:
                # Glob intersection is undecidable in general; disjoint literals are only a weak clue.
                    add(bag, "insufficient_information", "trigger_overlap_unknown",
                        "Path globs cannot be proven disjoint by the lightweight overlap check.",
                        workflows=[left_id, right_id], event=left["event"])
                    continue
            add(bag, "heuristic_suggestion", "overlapping_triggers",
                "Workflows listen to the same event; verify whether the same change launches duplicate work.",
                workflows=[left_id, right_id], event=left["event"],
                paths=[left_paths, right_paths], paths_ignore=[left_ignore, right_ignore])


def _workflow_calls(workflows: list[dict[str, Any]], bag: dict[str, list[dict[str, Any]]]) -> None:
    by_id = {wf["id"]: wf for wf in workflows}
    by_base = {wf["id"].split("/")[-1]: wf["id"] for wf in workflows}
    for workflow in workflows:
        for job in workflow["jobs"]:
            target = job.get("calls_workflow")
            if target:
                normalized = target.replace("\\", "/").removesuffix(".yml").removesuffix(".yaml")
                matches = [wid for wid in by_id if wid.endswith(normalized) or wid == normalized]
                if not matches and normalized.split("/")[-1] in by_base:
                    matches = [by_base[normalized.split("/")[-1]]]
                if not matches:
                    add(bag, "insufficient_information", "unresolved_local_workflow",
                        "A local reusable workflow reference does not resolve in the analyzed input set; sibling files may be outside this analysis scope.",
                        workflow=workflow["id"], job=job["id"], target=target)
                elif len(matches) > 1:
                    add(bag, "insufficient_information", "ambiguous_local_workflow",
                        "The local reusable workflow reference has multiple possible targets.",
                        workflow=workflow["id"], job=job["id"], candidates=matches)
            if job.get("calls_remote_workflow"):
                add(bag, "insufficient_information", "external_reusable_workflow",
                    "A remote reusable workflow is referenced; its jobs and costs are unavailable in this input.",
                    workflow=workflow["id"], job=job["id"])
                if not job.get("remote_workflow_pinned_to_sha"):
                    add(bag, "potential_risk", "remote_workflow_not_sha_pinned",
                        "A remote reusable workflow reference is not pinned to a full commit SHA.",
                        workflow=workflow["id"], job=job["id"], ref=job.get("remote_workflow_ref"))


def _security_checks(workflows: list[dict[str, Any]], bag: dict[str, list[dict[str, Any]]]) -> None:
    for workflow in workflows:
        if workflow.get("permissions") is None:
            add(bag, "insufficient_information", "implicit_permissions",
                "Workflow permissions are not explicit; repository or organization defaults affect effective access.",
                workflow=workflow["id"])
        if workflow.get("permissions") == "write-all":
            add(bag, "potential_risk", "write_all_permissions", "Workflow grants write-all permissions.", workflow=workflow["id"])
        if workflow.get("permissions") == "read-all":
            add(bag, "potential_risk", "read_all_permissions", "Workflow grants read-all permissions; narrower scopes may reduce impact.", workflow=workflow["id"])
        for job in workflow["jobs"]:
            permissions = job.get("permissions")
            if permissions == "write-all":
                add(bag, "potential_risk", "write_all_permissions", "Job grants write-all permissions.",
                    workflow=workflow["id"], job=job["id"])
            if permissions is None and workflow.get("permissions") is None:
                add(bag, "insufficient_information", "implicit_job_permissions",
                    "Effective job permissions cannot be derived from this workflow file alone.",
                    workflow=workflow["id"], job=job["id"])
            for step in job.get("steps", []):
                if step.get("kind") == "action":
                    if not step.get("pinned_to_sha") and not step.get("pinned_to_digest") and not step.get("uses", "").startswith("./"):
                        add(bag, "potential_risk", "action_not_sha_pinned",
                            "An action reference is not pinned to a full 40-character commit SHA.",
                            workflow=workflow["id"], job=job["id"], uses=step.get("uses"))
                    uses = step.get("uses", "").lower()
                    if uses.startswith("actions/checkout@") and step.get("with", {}).get("persist-credentials") is True:
                        add(bag, "potential_risk", "checkout_credentials_persist",
                            "Checkout credentials persist for later steps unless explicitly disabled.",
                            workflow=workflow["id"], job=job["id"])
            if any(t.get("event") == "pull_request_target" for t in workflow.get("triggers", [])):
                add(bag, "potential_risk", "privileged_untrusted_trigger",
                    "pull_request_target needs careful separation of untrusted code from privileged tokens and secrets.",
                    workflow=workflow["id"], job=job["id"])
            if job.get("environment") and not isinstance(job.get("environment"), dict):
                add(bag, "insufficient_information", "environment_protection_external",
                    "Environment protection and required reviewers are configured outside this workflow file.",
                    workflow=workflow["id"], job=job["id"], environment=job.get("environment"))


def _artifact_checks(workflows: list[dict[str, Any]], bag: dict[str, list[dict[str, Any]]]) -> None:
    producers: dict[str, list[tuple[str, str, dict[str, Any]]]] = defaultdict(list)
    consumers = []
    for workflow in workflows:
        for job in workflow["jobs"]:
            artifacts = job.get("artifacts", {})
            action_artifact_steps = [step for step in job.get("steps", [])
                                     if step.get("kind") == "action" and step.get("artifact_operation")]
            if action_artifact_steps and not artifacts:
                add(bag, "insufficient_information", "artifact_integrity_unmodeled",
                    "Artifact upload/download actions exist, but digest, immutability, and promotion metadata are unavailable in the normalized job.",
                    workflow=workflow["id"], job=job["id"])
            if isinstance(artifacts, list):
                artifacts = {"produces": artifacts}
            if not isinstance(artifacts, dict):
                add(bag, "insufficient_information", "artifact_model_invalid",
                    "Artifact metadata is not an object and cannot be checked.", workflow=workflow["id"], job=job["id"])
                continue
            for artifact in artifacts.get("produces", []):
                if isinstance(artifact, dict) and isinstance(artifact.get("name"), str):
                    producers[artifact["name"]].append((workflow["id"], job["id"], artifact))
            for artifact in artifacts.get("consumes", []):
                if isinstance(artifact, dict):
                    consumers.append((workflow, job, artifact))
            if job.get("deploys") is True and not artifacts.get("consumes"):
                add(bag, "insufficient_information", "deployment_artifact_unmodeled",
                    "Deployment job has no declared artifact input; static YAML analysis cannot determine whether it rebuilds or promotes validated output.",
                    workflow=workflow["id"], job=job["id"])
    for workflow, job, artifact in consumers:
        name = artifact.get("name")
        sources = producers.get(name, [])
        if not sources:
            add(bag, "insufficient_information", "artifact_producer_unknown",
                "No matching artifact producer is represented in the analyzed pipeline set.",
                workflow=workflow["id"], job=job["id"], artifact=name)
        if len(sources) > 1:
            add(bag, "insufficient_information", "artifact_source_ambiguous",
                "Multiple producers declare this artifact name; the promoted source cannot be matched statically.",
                workflow=workflow["id"], job=job["id"], artifact=name,
                sources=[f"{source_workflow}.{source_job}" for source_workflow, source_job, _ in sources])
        if artifact.get("verified_digest") is not True:
            add(bag, "potential_risk", "artifact_digest_not_verified",
                "Consumed artifact does not declare digest or signature verification.",
                workflow=workflow["id"], job=job["id"], artifact=name)
        for source_workflow, source_job, produced in sources:
            produced_digest = produced.get("digest")
            consumed_digest = artifact.get("digest")
            if len(sources) == 1 and produced_digest is not None and consumed_digest is not None:
                normalize = lambda value: str(value).strip().lower().removeprefix("sha256:")
                if normalize(produced_digest) != normalize(consumed_digest):
                    add(bag, "confirmed_violation", "artifact_digest_mismatch",
                        "Consumed artifact digest differs from the only represented producer.",
                        workflow=workflow["id"], job=job["id"], artifact=name,
                        producer=f"{source_workflow}.{source_job}", produced_digest=produced_digest,
                        consumed_digest=consumed_digest)
            elif len(sources) == 1:
                add(bag, "insufficient_information", "artifact_digest_comparison_unavailable",
                    "Producer and consumer digests are both required to compare promoted artifact identity.",
                    workflow=workflow["id"], job=job["id"], artifact=name,
                    producer_digest_present=produced_digest is not None,
                    consumer_digest_present=consumed_digest is not None)
            if produced.get("immutable") is not True:
                add(bag, "potential_risk", "artifact_mutability_unverified",
                    "Produced artifact is not declared immutable for promotion.",
                    workflow=source_workflow, job=source_job, artifact=name)
            if produced.get("digest") is None and produced.get("signed_attestation") is not True:
                add(bag, "insufficient_information", "artifact_provenance_unmodeled",
                    "Produced artifact declares neither a digest nor a signed attestation.",
                    workflow=source_workflow, job=source_job, artifact=name)
    for workflow in workflows:
        for job in workflow["jobs"]:
            for step in job.get("steps", []):
                if step.get("kind") != "action" or "actions/cache@" not in step.get("uses", "").lower():
                    continue
                key = step.get("with", {}).get("key")
                if not key:
                    add(bag, "potential_risk", "cache_key_missing", "Cache action has no explicit key.",
                        workflow=workflow["id"], job=job["id"])
                elif not any(token in str(key).lower() for token in ("hashfiles", "lock", "version", "os")):
                    add(bag, "heuristic_suggestion", "cache_invalidation_unclear",
                        "Cache key has no obvious dependency hash, lockfile, tool version, or OS component; verify invalidation and restore behavior.",
                        workflow=workflow["id"], job=job["id"])


def _redundancy_checks(workflows: list[dict[str, Any]], bag: dict[str, list[dict[str, Any]]]) -> None:
    seen: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for workflow in workflows:
        for job in workflow["jobs"]:
            for step in job.get("steps", []):
                if step.get("kind") == "run" and step.get("run_sha256"):
                    seen[step["run_sha256"]].append((workflow["id"], job["id"]))
    for digest, locations in seen.items():
        distinct = sorted(set(locations))
        if len(distinct) > 1:
            add(bag, "heuristic_suggestion", "repeated_commands",
                "Identical normalized run blocks appear in multiple jobs; check whether reuse, artifact promotion, or consolidation fits their isolation requirements.",
                jobs=distinct, run_sha256=digest)


def analyze(pipeline: Any) -> dict[str, Any]:
    root = validate_pipeline(pipeline)
    bag = buckets()
    workflows = root["workflows"]
    graphs = [_workflow_graph(workflow) for workflow in workflows]
    for graph in graphs:
        graph_workflow = next(workflow for workflow in workflows if workflow["id"] == graph["workflow"])
        for error in graph["dependency_errors"]:
            if error["kind"] == "cycle":
                add(bag, "confirmed_violation", "dependency_cycle", "Job dependency graph contains a cycle.", workflow=graph["workflow"], jobs=error["jobs"])
            else:
                add(bag, "confirmed_violation", "invalid_dependency", "A job needs a job id that does not exist in this workflow.", workflow=graph["workflow"], **error)
        if any(job.get("duration_min") is None or job.get("matrix", {}).get("count") is None for job in graph_workflow["jobs"]):
            add(bag, "insufficient_information", "job_duration_unknown",
                "At least one job duration is unknown; critical-path time is only a lower bound.", workflow=graph["workflow"])
        if any(job.get("matrix", {}).get("max_parallel_dynamic") for job in graph_workflow["jobs"]):
            add(bag, "insufficient_information", "critical_path_parallelism_unknown",
                "At least one matrix concurrency limit is dynamic; the computed critical path is a lower bound.", workflow=graph["workflow"])
    _trigger_issues(workflows, bag)
    _workflow_calls(workflows, bag)
    _security_checks(workflows, bag)
    _artifact_checks(workflows, bag)
    _redundancy_checks(workflows, bag)
    for workflow in workflows:
        for job in workflow["jobs"]:
            if job.get("matrix", {}).get("count") is None:
                add(bag, "insufficient_information", "dynamic_matrix_size",
                    "Matrix cardinality is dynamic or cannot be derived statically.", workflow=workflow["id"], job=job["id"])
            if job.get("matrix", {}).get("max_parallel_dynamic"):
                add(bag, "insufficient_information", "dynamic_matrix_parallelism",
                    "Matrix concurrency is dynamic; developer wait is a lower bound until the resolved concurrency is measured.",
                    workflow=workflow["id"], job=job["id"])
    return {
        "tool": "analyze",
        "schema_version": "1.0",
        "provider": root["provider"],
        "workflows": graphs,
        "diagnostics": bag,
        "diagnostic_counts": {key: len(value) for key, value in bag.items()},
    }


def affected_components(changed_paths: list[str], components: list[dict[str, Any]]) -> dict[str, Any]:
    if not isinstance(changed_paths, list) or not all(isinstance(path, str) for path in changed_paths):
        raise ValueError("changed_paths must be an array of strings")
    if not isinstance(components, list):
        raise ValueError("components must be an array")
    affected = []
    unmatched = []
    for path in changed_paths:
        matches = []
        for component in components:
            component = obj(component, "component")
            name = text(component.get("name"), "component.name")
            patterns = arr(component.get("paths"), f"component {name}.paths")
            if any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns):
                matches.append(name)
        if matches:
            affected.extend(matches)
        else:
            unmatched.append(path)
    return {"tool": "affected", "changed_paths": changed_paths, "components": sorted(set(affected)), "unmatched_paths": unmatched,
            "classification": "heuristic_suggestion", "note": "Glob matching is a declared path map, not a dependency graph; include shared code and generated inputs explicitly."}

