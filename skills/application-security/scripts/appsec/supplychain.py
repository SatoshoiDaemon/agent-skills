"""Read-only dependency inventory and SARIF candidate normalizer."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .common import InputError, MAX_INPUT_BYTES, parse_json, read_bytes, read_json, result, safe_identifier

_NPM_NAME = re.compile(r"(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+\Z", re.I)
_NPM_VERSION = re.compile(r"[0-9][A-Za-z0-9.+!_-]{0,127}\Z")
_SAFE_REPO_PATH = re.compile(r"[A-Za-z0-9_.@ -]{1,128}(?:/[A-Za-z0-9_.@ -]{1,128}){0,15}\Z")
_TOKEN_SHAPE = re.compile(r"(?:\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bxox[baprs]-[A-Za-z0-9-]{20,}\b|\bAIza[0-9A-Za-z_-]{30,}\b|\b[A-Za-z0-9_-]{40,}\b)", re.I)


def inspect_dependencies(path: str) -> dict[str, Any]:
    raw = read_bytes(path, limit=MAX_INPUT_BYTES * 4)
    name = Path(path).name if path != "-" else "stdin"
    dependencies: list[dict[str, Any]] = []
    unsupported: list[str] = []
    if name.endswith(("package-lock.json", "npm-shrinkwrap.json")) or raw.lstrip().startswith(b"{"):
        try:
            lock = parse_json(raw)
        except InputError as exc:
            raise InputError("Dependency input is not valid UTF-8 JSON; values omitted.") from exc
        version = lock.get("lockfileVersion") if isinstance(lock, dict) else None
        packages = lock.get("packages") if isinstance(lock, dict) else None
        if version not in (2, 3) or not isinstance(packages, dict):
            return result("INCOMPLETE", "npm lockfile format is unsupported or incomplete.", detected_format="npm-lockfile", dependency_count=0, unsupported_entries=["Only npm package-lock/shrinkwrap v2/v3 with a packages map is supported."], findings=[], limitations=["This command inventories versions only; it does not query vulnerability databases, prove reachability, inspect install scripts, or validate package integrity."])
        roots = packages.get("", {})
        direct_names = set()
        if isinstance(roots, dict):
            for group in ("dependencies", "devDependencies", "optionalDependencies"):
                values = roots.get(group, {})
                if isinstance(values, dict):
                    direct_names.update(values.keys())
        for package_index, (package_path, record) in enumerate(packages.items()):
            if not package_path or not package_path.startswith("node_modules/") or not isinstance(record, dict):
                continue
            package_name = package_path.removeprefix("node_modules/")
            if "/node_modules/" in package_name:
                package_name = package_name.rsplit("/node_modules/", 1)[-1]
            version_candidate = record.get("version") if isinstance(record.get("version"), str) else None
            version_value = version_candidate if version_candidate and _NPM_VERSION.fullmatch(version_candidate) else None
            if not _NPM_NAME.fullmatch(package_name) or len(package_name) > 214 or _TOKEN_SHAPE.search(package_name):
                unsupported.append(f"package-{package_index + 1}: invalid or unsafe package identifier omitted")
                package_name = f"untrusted-package-{package_index + 1}"
            if version_candidate and (version_value is None or _TOKEN_SHAPE.search(version_candidate)):
                unsupported.append(f"package-{package_index + 1}: invalid or unsafe version omitted")
                version_value = None
            dependencies.append({"name": package_name, "version": version_value, "direct": package_name in direct_names, "optional": bool(record.get("optional", False)), "pinned": bool(version_value)})
        detected = f"npm-lockfile-v{version}"
    else:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise InputError("Dependency input is not UTF-8 text.") from exc
        detected = "requirements-txt"
        for line_number, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith(("-r ", "--requirement ", "-c ", "--constraint ", "-e ", "--editable ", "--index-url", "--extra-index-url")):
                unsupported.append(f"line-{line_number}: include, editable or index directive requires external resolution")
                continue
            match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[A-Za-z0-9_,.-]+\])?\s*(==\s*([A-Za-z0-9][A-Za-z0-9.+!_-]*))?(?:\s+--hash=[A-Za-z0-9:=_-]+)*", line)
            if not match:
                unsupported.append(f"line-{line_number}: unsupported requirement syntax")
                continue
            package_name, version_value = match.group(1), match.group(3)
            if len(package_name) > 214 or _TOKEN_SHAPE.search(package_name):
                unsupported.append(f"line-{line_number}: unsafe package identifier omitted")
                package_name = f"untrusted-package-line-{line_number}"
            if version_value and (len(version_value) > 128 or _TOKEN_SHAPE.search(version_value)):
                unsupported.append(f"line-{line_number}: unsafe version omitted")
                version_value = None
            dependencies.append({"name": package_name, "version": version_value, "direct": True, "optional": False, "pinned": bool(version_value)})
    findings = [{"classification": "potential_risk", "severity": None, "confidence": "high", "code": "unpinned_requirement", "package": dep["name"], "message": "Version is not immutably pinned in this supported input format."} for dep in dependencies if not dep.get("pinned")]
    status = "INCOMPLETE" if unsupported or findings else "PASS"
    return result(status, "Dependency inventory parsed; vulnerability status and build integrity were not assessed.", detected_format=detected, dependency_count=len(dependencies), dependencies=sorted(dependencies, key=lambda item: (item["name"].lower(), str(item.get("version")))), unsupported_entries=unsupported[:500], findings=findings, limitations=["Supported inputs: npm package-lock/shrinkwrap v2 or v3; simple requirements.txt name==version lines. Other manifest and lockfile formats are not claimed.", "No network/database lookup, dependency resolution, exploitability, package source integrity, build provenance, SBOM completeness, or malware analysis is performed.", "URLs, hashes and arbitrary dependency metadata are omitted from output to avoid leaking embedded credentials or sensitive registry details."])


def normalize_sarif(path: str) -> dict[str, Any]:
    report = read_json(path)
    if not isinstance(report, dict) or report.get("version") != "2.1.0" or not isinstance(report.get("runs"), list):
        return result("INCOMPLETE", "SARIF is missing, malformed or not version 2.1.0.", errors=[{"code": "unsupported_sarif", "message": "Expected SARIF 2.1.0 with a runs array."}], findings=[])
    normalized: list[dict[str, Any]] = []
    warnings: list[dict[str, str]] = []
    total_processed = 0
    for run_index, run in enumerate(report["runs"]):
        if not isinstance(run, dict):
            warnings.append({"code": "invalid_run", "pointer": f"/runs/{run_index}", "message": "Non-object SARIF run was skipped."})
            continue
        driver = run.get("tool", {}).get("driver", {}) if isinstance(run.get("tool"), dict) else {}
        tool_name = safe_identifier(driver.get("name"), limit=80)
        rules = driver.get("rules", []) if isinstance(driver, dict) else []
        rule_map = {}
        if isinstance(rules, list):
            for rule in rules:
                if isinstance(rule, dict) and isinstance(rule.get("id"), str):
                    rule_map[rule["id"]] = rule
        results = run.get("results", [])
        if not isinstance(results, list):
            warnings.append({"code": "invalid_results", "pointer": f"/runs/{run_index}/results", "message": "Run results are not an array."})
            continue
        remaining = max(0, 10_000 - total_processed)
        for result_index, item in enumerate(results[:remaining]):
            if not isinstance(item, dict):
                continue
            raw_rule = item.get("ruleId")
            rule_id = safe_identifier(raw_rule)
            locations = item.get("locations", [])
            physical = locations[0].get("physicalLocation", {}) if locations and isinstance(locations[0], dict) else {}
            artifact = physical.get("artifactLocation", {}) if isinstance(physical, dict) else {}
            uri = artifact.get("uri") if isinstance(artifact, dict) else None
            region = physical.get("region", {}) if isinstance(physical, dict) else {}
            line_candidate = region.get("startLine") if isinstance(region, dict) else None
            line = line_candidate if isinstance(line_candidate, int) and not isinstance(line_candidate, bool) and 1 <= line_candidate <= 1_000_000_000 else None
            safe_path = None
            if isinstance(uri, str) and len(uri) < 1024 and "\n" not in uri and "?" not in uri and "#" not in uri and "://" not in uri:
                candidate = uri.replace("\\", "/")
                if not candidate.startswith("/") and ".." not in candidate.split("/") and _SAFE_REPO_PATH.fullmatch(candidate) and not _TOKEN_SHAPE.search(candidate):
                    safe_path = candidate
            code = safe_identifier(rule_id, limit=128)
            identity = f"{run_index}:{result_index}:{code}:{safe_path or ''}:{line or 0}"
            finding_id = "SARIF-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20]
            rule = rule_map.get(raw_rule, {}) if isinstance(raw_rule, str) else {}
            props = rule.get("properties", {}) if isinstance(rule, dict) else {}
            cwes = []
            tags = props.get("tags", []) if isinstance(props, dict) else []
            if isinstance(tags, list):
                cwes = sorted({tag.upper() for tag in tags if isinstance(tag, str) and re.fullmatch(r"cwe-[0-9]+", tag, re.I)})
            normalized.append({
                "schema_id": "appsec.finding/v1",
                "id": finding_id,
                "title": f"Unverified scanner result: {code}",
                "description": "The scanner reported a result; its original message is omitted because tool output is untrusted and can contain secrets or instructions.",
                "classification": "heuristic_suspicion",
                "severity": None,
                "confidence": "low",
                "verification_state": "not_verified",
                "component": tool_name,
                "location": {"path": safe_path, "line": line, "symbol": None, "uri": None},
                "cwe": cwes,
                "cve": [],
                "asvs_references": [],
                "requirement_ids": [],
                "invariant_ids": [],
                "evidence": [{"kind": "scanner_output", "source": f"SARIF run {run_index + 1} / {tool_name}", "method": f"Parsed SARIF 2.1.0 rule {code}", "observed_at": __import__("appsec.common", fromlist=["now_utc"]).now_utc(), "scope": "Reported location only; reachability and runtime behavior not established.", "result": "Unverified candidate result.", "limitations": ["Original message and properties omitted.", "Scanner execution provenance and target scope require independent verification."], "sanitized": True}],
                "root_cause": "Unverified tool output; root cause has not been established.",
                "impact": "Not established.",
                "conditions": [],
                "reach": "Unknown.",
                "remediation": "Reproduce and assess the affected code path before remediation decisions.",
                "compensating_controls": [],
                "residual_risk": "Unassessed.",
                "fix_state": "unknown",
                "regression_tests": [],
                "references": [],
                "dates": {"first_observed": None, "last_verified": None, "fixed_at": None},
                "tool_level": safe_identifier(item.get("level"), limit=32),
            })
        if len(results) > remaining:
            warnings.append({"code": "result_limit_reached", "pointer": f"/runs/{run_index}/results", "message": "The configured SARIF result limit was reached."})
        total_processed += min(len(results), remaining)
        if total_processed >= 10_000:
            if run_index + 1 < len(report["runs"]) or len(results) > remaining:
                warnings.append({"code": "global_result_limit_reached", "pointer": "/runs", "message": "Only the first 10000 SARIF results across the document were processed."})
            break
    return result("INCOMPLETE", "SARIF results were normalized as unverified heuristics.", schema_id="appsec.sarif-normalization/v1", findings=normalized, warnings=warnings, limitations=["A scanner result is not a confirmed vulnerability; validate target, tool/ruleset version, source location, reachability and exploitability.", "Original messages, code snippets, arbitrary properties and raw tool output were not copied.", "Tool severity is preserved only as a non-authoritative tool_level; it is not a verified severity assessment."])
