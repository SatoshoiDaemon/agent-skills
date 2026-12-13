"""Build an explicit, reviewable failure-impact-and-recovery matrix."""

from __future__ import annotations

from typing import Any

from .common import mapping, sequence, string


def generate(data: dict[str, Any]) -> dict[str, Any]:
    components = sequence(data.get("components"), "components")
    failures = sequence(data.get("failures"), "failures")
    responses = sequence(data.get("responses", []), "responses")
    if not components or not failures:
        raise ValueError("components and failures must both be non-empty")
    component_map: dict[str, dict[str, Any]] = {}
    for i, raw in enumerate(components):
        component = mapping(raw, f"components[{i}]")
        name = string(component.get("name"), f"components[{i}].name")
        if name in component_map:
            raise ValueError(f"duplicate component name: {name}")
        component_map[name] = component
    failure_map: list[dict[str, Any]] = []
    for i, raw in enumerate(failures):
        failure = mapping(raw, f"failures[{i}]")
        mode = string(failure.get("mode"), f"failures[{i}].mode")
        target = failure.get("component")
        if target is not None:
            target = string(target, f"failures[{i}].component")
            if target not in component_map:
                raise ValueError(f"failure {mode} refers to unknown component {target}")
        failure_map.append({**failure, "mode": mode, "component": target})
    response_map: dict[tuple[str, str], dict[str, Any]] = {}
    for i, raw in enumerate(responses):
        response = mapping(raw, f"responses[{i}]")
        comp = string(response.get("component"), f"responses[{i}].component")
        mode = string(response.get("mode"), f"responses[{i}].mode")
        if comp not in component_map:
            raise ValueError(f"response refers to unknown component {comp}")
        response_map[(comp, mode)] = response

    matrix = []
    for failure in failure_map:
        targets = [failure["component"]] if failure["component"] else list(component_map)
        for comp_name in targets:
            component = component_map[comp_name]
            response = response_map.get((comp_name, failure["mode"]), {})
            matrix.append({
                "component": comp_name,
                "failure_mode": failure["mode"],
                "trigger_or_evidence": failure.get("symptom", "unspecified"),
                "affected_invariants": component.get("critical_invariants", []),
                "dependency_context": component.get("dependencies", []),
                "user_or_system_impact": response.get("impact", "unspecified"),
                "detection": response.get("detection", "unspecified"),
                "recovery_mechanism": response.get("recovery", "unspecified"),
                "expected_guarantee": response.get("guarantee", "unspecified"),
                "validation_evidence": response.get("evidence", "unspecified"),
                "owner": response.get("owner", "unspecified"),
                "needs_review": not bool(response),
            })
    return {
        "rows": matrix,
        "row_count": len(matrix),
        "unresolved_row_count": sum(row["needs_review"] for row in matrix),
        "limitations": ["Rows without an explicit response are intentionally marked unspecified; the generator does not invent recovery behavior or guarantees.", "This is a checklist aid, not a reliability proof, threat model, or substitute for validating actual deployment dependencies."],
    }
