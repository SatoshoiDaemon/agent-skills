"""GitHub Actions YAML adapter. YAML is parsed safely and never executed."""

from __future__ import annotations

import hashlib
import itertools
import re
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - environment dependent
    yaml = None


def _loader():
    if yaml is None:
        raise ValueError("GitHub Actions YAML parsing requires PyYAML; install scripts/requirements.txt")

    class StrictLoader(yaml.SafeLoader):
        pass

    # YAML 1.1 treats the GitHub key `on` as boolean. Keep only YAML 1.2 booleans.
    StrictLoader.yaml_implicit_resolvers = {
        key: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:bool"]
        for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    StrictLoader.add_implicit_resolver(
        "tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$", re.IGNORECASE), list("tTfF")
    )

    def construct_mapping(loader, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                raise ValueError("YAML merge keys are unsupported; expand the mapping explicitly")
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                raise ValueError(f"duplicate YAML key: {key}")
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    StrictLoader.add_constructor("tag:yaml.org,2002:map", construct_mapping)
    return StrictLoader


def _matrix(strategy: Any) -> dict[str, Any]:
    if not isinstance(strategy, dict):
        return {"count": 1, "max_parallel": None}
    matrix = strategy.get("matrix")
    if not isinstance(matrix, dict):
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": 1, "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}
    axes = [value for key, value in matrix.items() if key not in {"include", "exclude"}]
    if any(not isinstance(axis, list) for axis in axes):
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": None, "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}
    count = 1
    for axis in axes:
        count *= len(axis)
    # Exclusions can be counted exactly for literal, ordinary matrix dimensions.
    excludes = matrix.get("exclude", [])
    includes = matrix.get("include", [])
    if not isinstance(excludes, list) or not isinstance(includes, list):
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": None, "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}
    if includes:
        # Matrix include may augment existing tuples or add new tuples depending on overlaps.
        # Refuse a potentially wrong cardinality instead of undercounting a budget.
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": None, "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}
    try:
        combos = [dict(zip([key for key, value in matrix.items() if key not in {"include", "exclude"}], values))
                  for values in itertools.product(*axes)]
        def matches(combo: dict[str, Any], item: dict[str, Any]) -> bool:
            return all(key in combo and combo[key] == value for key, value in item.items())
        combos = [combo for combo in combos if not any(isinstance(ex, dict) and matches(combo, ex) for ex in excludes)]
        for include in includes:
            if isinstance(include, dict) and not any(matches(combo, include) for combo in combos):
                combos.append(include)
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": len(combos), "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}
    except (TypeError, ValueError):
        parallel = strategy.get("max-parallel")
        dynamic = parallel is not None and (not isinstance(parallel, int) or isinstance(parallel, bool))
        return {"count": None, "max_parallel": parallel if not dynamic else None, **({"max_parallel_dynamic": True} if dynamic else {})}


def _triggers(raw: Any) -> list[dict[str, Any]]:
    if isinstance(raw, str):
        events = {raw: None}
    elif isinstance(raw, list):
        events = {str(event): None for event in raw}
    elif isinstance(raw, dict):
        events = raw
    elif raw is None:
        events = {}
    else:
        raise ValueError("workflow `on` must be a string, array, or object")
    output = []
    for event, config in events.items():
        item: dict[str, Any] = {"event": str(event)}
        if isinstance(config, dict):
            for key in ("branches", "branches-ignore", "paths", "paths-ignore", "types"):
                if key in config:
                    value = config[key]
                    if isinstance(value, str):
                        value = [value]
                    item[key.replace("-", "_")] = value
        output.append(item)
    return output


def _action_step(step: dict[str, Any]) -> dict[str, Any]:
    action = str(step.get("uses", ""))
    ref = action.rsplit("@", 1)[1] if "@" in action else None
    action_lower = action.lower()
    return {
        "kind": "action",
        "name": str(step.get("name", "")),
        "uses": action,
        "ref": ref,
        "pinned_to_sha": bool(ref and re.fullmatch(r"[0-9a-fA-F]{40}", ref)),
        "pinned_to_digest": bool(ref and re.fullmatch(r"sha256:[0-9a-fA-F]{64}", ref)),
        "artifact_operation": "produce" if action_lower.startswith("actions/upload-artifact@") else
                              "consume" if action_lower.startswith("actions/download-artifact@") else None,
        "with": {key: step.get("with", {}).get(key) for key in ("name", "path", "key", "restore-keys", "retention-days", "persist-credentials")
                 if isinstance(step.get("with"), dict) and key in step["with"]},
    }


def _step(step: Any) -> dict[str, Any]:
    if not isinstance(step, dict):
        raise ValueError("workflow step must be an object")
    if "uses" in step:
        return _action_step(step)
    if "run" in step:
        run = str(step.get("run", ""))
        normalized = " ".join(run.split())
        return {
            "kind": "run",
            "name": str(step.get("name", "")),
            "run_sha256": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
            "run_bytes": len(run.encode("utf-8")),
            "shell": step.get("shell"),
            "working_directory": step.get("working-directory"),
            "run_category": _run_category(normalized),
        }
    return {"kind": "other", "name": str(step.get("name", ""))}


def _run_category(command: str) -> str:
    lower = command.lower()
    if re.search(r"\b(npm ci|pnpm install|yarn install|pip install|poetry install|cargo fetch|go mod download|bundle install)\b", lower):
        return "dependency-install"
    if re.search(r"\b(test|pytest|jest|vitest|go test|cargo test)\b", lower):
        return "test"
    if re.search(r"\b(build|compile|make)\b", lower):
        return "build"
    if re.search(r"\b(lint|ruff|eslint|mypy|typecheck)\b", lower):
        return "lint"
    if re.search(r"\b(scan|audit|trivy|semgrep|codeql|gitleaks)\b", lower):
        return "security-audit"
    if re.search(r"\b(deploy|publish|release|push)\b", lower):
        return "deployment"
    return "other"


def _runner(value: Any) -> dict[str, Any]:
    labels = value if isinstance(value, list) else [value]
    label = ",".join(str(item) for item in labels)
    lower = label.lower()
    kind = "self-hosted" if "self-hosted" in lower else "hosted" if label else "unknown"
    runner = {"kind": kind, "label": label or None, "billing_multiplier": 0.0 if kind == "self-hosted" else None}
    if kind == "self-hosted":
        runner["pool_id"] = label or "self-hosted-default"
    return runner


def _workflow(path: Path, root: Path, data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    workflow_id = path.relative_to(root).as_posix()
    if workflow_id.endswith((".yml", ".yaml")):
        workflow_id = workflow_id.rsplit(".", 1)[0]
    if "jobs" not in data or not isinstance(data["jobs"], dict):
        raise ValueError(f"{path} has no jobs mapping")
    jobs = []
    for job_id, raw_job in data["jobs"].items():
        if not isinstance(raw_job, dict):
            raise ValueError(f"job {job_id} in {path} must be an object")
        needs = raw_job.get("needs", [])
        if isinstance(needs, str):
            needs = [needs]
        if not isinstance(needs, list):
            raise ValueError(f"job {job_id} needs must be a string or array")
        uses = raw_job.get("uses")
        local_call = None
        remote_call = False
        remote_workflow_ref = None
        if isinstance(uses, str):
            if uses.startswith("./"):
                local_call = uses[2:]
            elif ".github/workflows/" in uses and "@" in uses:
                remote_call = True
                remote_workflow_ref = uses.rsplit("@", 1)[1]
        steps = raw_job.get("steps", [])
        if steps is None:
            steps = []
        if not isinstance(steps, list):
            raise ValueError(f"job {job_id} steps must be an array")
        job: dict[str, Any] = {
            "id": str(job_id),
            "needs": [str(item) for item in needs],
            "duration_min": None,
            "runs_on": _runner(raw_job.get("runs-on")) if "runs-on" in raw_job else {"kind": "unknown", "label": None, "billing_multiplier": None},
            "matrix": _matrix(raw_job.get("strategy")),
            "steps": [_step(step) for step in steps],
            "permissions": raw_job.get("permissions", data.get("permissions")),
            "environment": raw_job.get("environment"),
            "timeout_minutes": raw_job.get("timeout-minutes"),
            "calls_workflow": local_call,
            "calls_remote_workflow": remote_call,
            "remote_workflow_ref": remote_workflow_ref,
            "remote_workflow_pinned_to_sha": bool(remote_workflow_ref and re.fullmatch(r"[0-9a-fA-F]{40}", remote_workflow_ref)),
        }
        if "duration-min" in raw_job:
            job["duration_min"] = raw_job["duration-min"]
        jobs.append(job)
    return {
        "id": workflow_id,
        "name": str(data.get("name", path.name)),
        "triggers": _triggers(data.get("on")),
        "permissions": data.get("permissions"),
        "jobs": jobs,
    }


def load(path: str | Path) -> dict[str, Any]:
    """Parse one workflow YAML file or a directory of workflow files."""
    target = Path(path).expanduser().resolve()
    if not target.exists():
        raise ValueError(f"workflow path does not exist: {target}")
    if target.is_file():
        files = [target]
        root = target.parent
    elif target.is_dir():
        files = sorted([*target.glob("*.yml"), *target.glob("*.yaml")])
        root = target
    else:
        raise ValueError(f"workflow path is not a regular file or directory: {target}")
    if not files:
        raise ValueError(f"no .yml or .yaml workflows found in {target}")
    loader = _loader()
    workflows = []
    for file in files:
        try:
            document = yaml.load(file.read_text(encoding="utf-8"), Loader=loader)
        except (OSError, UnicodeDecodeError, yaml.YAMLError, ValueError) as exc:
            raise ValueError(f"cannot parse {file.name}: {exc}") from exc
        workflows.append(_workflow(file, root, document))
    return {"schema_version": "1.0", "provider": "github-actions", "workflows": workflows}

