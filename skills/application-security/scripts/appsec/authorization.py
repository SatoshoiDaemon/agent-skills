"""Static analysis of the documented appsec.authorization-policy/v1 format."""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

from .common import result, safe_identifier

SCHEMA_ID = "appsec.authorization-policy/v1"


def _rows(value: Any) -> list[dict[str, Any]]:
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def _matches(value: str, pattern: Any) -> bool:
    return pattern in ("*", value)


def analyze(policy: Any, *, generate_cases: bool = True) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    gaps: list[dict[str, str]] = []
    findings: list[dict[str, Any]] = []
    if not isinstance(policy, dict) or policy.get("schema_id") != SCHEMA_ID:
        return result("INCOMPLETE", "Authorization policy format is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "pointer": "/schema_id", "message": f"Expected {SCHEMA_ID}."}], findings=[], generated_negative_cases=[])

    roles = {r.get("id"): r for r in _rows(policy.get("roles")) if isinstance(r.get("id"), str)}
    principals = {p.get("id"): p for p in _rows(policy.get("principals")) if isinstance(p.get("id"), str)}
    resources = {r.get("id"): r for r in _rows(policy.get("resources")) if isinstance(r.get("id"), str)}
    if not roles:
        gaps.append({"code": "roles_not_modeled", "pointer": "/roles", "message": "No roles are declared; effective permissions cannot be assessed."})
    if not principals:
        gaps.append({"code": "principals_not_modeled", "pointer": "/principals", "message": "No principals are declared; tenant and role assignments cannot be assessed."})
    if not resources:
        gaps.append({"code": "resources_not_modeled", "pointer": "/resources", "message": "No resources are declared; object-level policy behavior cannot be assessed."})

    for field in ("roles", "principals", "resources"):
        seen_ids: set[str] = set()
        for index, row in enumerate(_rows(policy.get(field))):
            if not isinstance(row.get("id"), str) or not row.get("id"):
                errors.append({"code": "missing_id", "pointer": f"/{field}/{index}/id", "message": "Entity identifier is required."})
            elif row["id"] in seen_ids:
                errors.append({"code": "duplicate_id", "pointer": f"/{field}/{index}/id", "message": "Entity identifier is duplicated."})
            else:
                seen_ids.add(row["id"])

    graph: dict[str, list[str]] = {role: [] for role in roles}
    for role_id, role in roles.items():
        parents = role.get("inherits", [])
        if not isinstance(parents, list):
            errors.append({"code": "invalid_inherits", "pointer": f"/roles/{role_id}/inherits", "message": "Role inheritance must be an array."})
            continue
        for parent in parents:
            if parent not in roles:
                errors.append({"code": "unresolved_role", "pointer": f"/roles/{role_id}/inherits", "message": "Role inheritance reference does not resolve."})
            else:
                graph[role_id].append(parent)
    active: set[str] = set()
    visited: set[str] = set()
    cycle_nodes: set[str] = set()

    def visit(node: str, stack: list[str]) -> None:
        if node in active:
            cycle_nodes.update(stack[stack.index(node):] if node in stack else [node])
            return
        if node in visited:
            return
        active.add(node)
        stack.append(node)
        for parent in graph.get(node, []):
            visit(parent, stack)
        stack.pop()
        active.remove(node)
        visited.add(node)

    for role_id in graph:
        visit(role_id, [])
    for role_id in sorted(cycle_nodes):
        errors.append({"code": "role_inheritance_cycle", "pointer": f"/roles/{role_id}/inherits", "message": "Role inheritance graph contains a cycle."})

    def effective_roles(role_ids: list[str]) -> set[str]:
        result_set: set[str] = set()
        pending = deque(role_ids)
        while pending:
            current = pending.popleft()
            if current in result_set or current not in roles:
                continue
            result_set.add(current)
            pending.extend(graph.get(current, []))
        return result_set

    grants_by_role: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for role_id, role in roles.items():
        grants = role.get("grants", [])
        if not isinstance(grants, list):
            errors.append({"code": "invalid_grants", "pointer": f"/roles/{role_id}/grants", "message": "Role grants must be an array."})
            continue
        for index, grant in enumerate(grants):
            if not isinstance(grant, dict):
                errors.append({"code": "invalid_grant", "pointer": f"/roles/{role_id}/grants/{index}", "message": "Grant must be an object."})
                continue
            if grant.get("effect") not in ("allow", "deny") or not isinstance(grant.get("action"), str) or not isinstance(grant.get("resource_type"), str):
                errors.append({"code": "invalid_grant_fields", "pointer": f"/roles/{role_id}/grants/{index}", "message": "Grant effect, action and resource_type are required."})
                continue
            scope = grant.get("tenant_scope", "same")
            if scope not in ("same", "any", "owner", "public"):
                errors.append({"code": "invalid_tenant_scope", "pointer": f"/roles/{role_id}/grants/{index}/tenant_scope", "message": "Tenant scope is not supported by this analyzer."})
                continue
            grants_by_role[role_id].append(grant)
            if grant["effect"] == "allow" and "properties" not in grant:
                gaps.append({"code": "property_scope_undeclared", "pointer": f"/roles/{role_id}/grants/{index}/properties", "message": "Grant does not declare whether property/field scope is restricted; property access will not be inferred as authorized."})
            if grant["effect"] == "allow" and (grant["action"] == "*" or grant["resource_type"] == "*" or scope == "any" or grant.get("properties") == ["*"]):
                findings.append({"id": f"AUTHZ-BROAD-{safe_identifier(role_id)}-{index + 1}", "classification": "potential_risk", "confidence": "medium", "role_id": role_id, "grant_index": index, "code": "broad_grant", "message": "Grant is broad; compare it to the required operation/resource matrix and explicit cross-tenant policy."})

    for principal_id, principal in principals.items():
        role_ids = principal.get("role_ids", [])
        if not isinstance(role_ids, list):
            errors.append({"code": "invalid_role_assignment", "pointer": f"/principals/{principal_id}/role_ids", "message": "Principal role_ids must be an array."})
            continue
        for role_id in role_ids:
            if role_id not in roles:
                errors.append({"code": "unresolved_principal_role", "pointer": f"/principals/{principal_id}/role_ids", "message": "Principal references an unknown role."})
        if not role_ids:
            gaps.append({"code": "principal_has_no_role", "pointer": f"/principals/{principal_id}/role_ids", "message": "Principal has no declared role; verify that this is intentional and deny-by-default is effective."})

    def grant_matches(grant: dict[str, Any], action: str, resource: dict[str, Any], principal: dict[str, Any], prop: str | None) -> bool:
        if not _matches(action, grant.get("action")) or not _matches(str(resource.get("type", "")), grant.get("resource_type")):
            return False
        scope = grant.get("tenant_scope", "same")
        if scope == "same" and principal.get("tenant_id") != resource.get("tenant_id"):
            return False
        if scope == "owner" and principal.get("id") != resource.get("owner_id"):
            return False
        if scope == "public" and resource.get("public") is not True:
            return False
        allowed_properties = grant.get("properties")
        if prop is not None:
            if not isinstance(allowed_properties, list) or ("*" not in allowed_properties and prop not in allowed_properties):
                return False
        return True

    def decision(principal: dict[str, Any], action: str, resource: dict[str, Any], prop: str | None = None) -> tuple[bool, list[str]]:
        matched: list[tuple[str, dict[str, Any]]] = []
        roles_for_principal = principal.get("role_ids", []) if isinstance(principal.get("role_ids", []), list) else []
        for role_id in effective_roles(roles_for_principal):
            for grant in grants_by_role.get(role_id, []):
                if grant_matches(grant, action, resource, principal, prop):
                    matched.append((role_id, grant))
        deny = [r for r, g in matched if g.get("effect") == "deny"]
        allow = [r for r, g in matched if g.get("effect") == "allow"]
        if deny and allow:
            return False, sorted(set(deny + allow))
        return bool(allow) and not deny, sorted(set(allow + deny))

    policy_evaluations = _rows(policy.get("evaluations"))
    all_actions = sorted(
        {grant.get("action") for grants in grants_by_role.values() for grant in grants if isinstance(grant.get("action"), str) and grant.get("action") != "*"}
        | {case.get("action") for case in policy_evaluations if isinstance(case.get("action"), str) and case.get("action") != "*"}
    )

    # Report explicit allow/deny overlap rather than relying on an accidental
    # policy engine precedence rule to hide contradictory intent.
    for principal_id, principal in principals.items():
        role_ids = principal.get("role_ids", []) if isinstance(principal.get("role_ids", []), list) else []
        for resource_id, resource in resources.items():
            for action in all_actions:
                matched: list[tuple[str, dict[str, Any]]] = []
                for role_id in effective_roles(role_ids):
                    for grant in grants_by_role.get(role_id, []):
                        if grant_matches(grant, action, resource, principal, None):
                            matched.append((role_id, grant))
                effects = {grant.get("effect") for _, grant in matched}
                if effects == {"allow", "deny"}:
                    findings.append({"id": f"AUTHZ-CONFLICT-{len(findings) + 1:04d}", "classification": "potential_risk", "confidence": "high", "code": "policy_conflict", "principal_id": principal_id, "resource_id": resource_id, "action": action, "matched_role_ids": sorted({role for role, _ in matched}), "message": "Effective policy contains both allow and deny rules for this principal/action/resource; confirm intended precedence and shadowed grants."})

    # Inheritance can silently add broad permissions to an apparently ordinary role.
    for role_id, role in roles.items():
        if role.get("privileged") is True or not graph.get(role_id):
            continue
        inherited = effective_roles([role_id]) - {role_id}
        broad = []
        for parent_id in inherited:
            for grant in grants_by_role.get(parent_id, []):
                action = str(grant.get("action", "")).lower()
                resource_type = str(grant.get("resource_type", "")).lower()
                if grant.get("effect") == "allow" and (grant.get("tenant_scope") == "any" or action == "*" or resource_type == "*" or any(term in action for term in ("admin", "delete", "manage", "write"))):
                    broad.append(parent_id)
        if broad:
            findings.append({"id": f"AUTHZ-INHERIT-{safe_identifier(role_id)}", "classification": "potential_risk", "confidence": "medium", "code": "inherited_privilege", "role_id": role_id, "inherited_from_role_ids": sorted(set(broad)), "message": "A non-privileged role inherits broad or privileged grants; validate intended role composition and assignment paths."})

    eval_rows = policy_evaluations
    observed: list[dict[str, Any]] = []
    for index, case in enumerate(eval_rows):
        principal = principals.get(case.get("principal_id"))
        resource = resources.get(case.get("resource_id"))
        action = case.get("action")
        if principal is None or resource is None or not isinstance(action, str):
            errors.append({"code": "invalid_evaluation_reference", "pointer": f"/evaluations/{index}", "message": "Evaluation must reference a declared principal, resource and action."})
            continue
        actual, matched_roles = decision(principal, action, resource, case.get("property"))
        expected = case.get("expected")
        observed.append({"case_id": safe_identifier(case.get("id", f"CASE-{index + 1}")), "expected": expected, "decision": "allow" if actual else "deny", "matched_role_ids": matched_roles})
        if not isinstance(expected, bool):
            errors.append({"code": "evaluation_expected_missing", "pointer": f"/evaluations/{index}/expected", "message": "Evaluation requires an explicit boolean oracle."})
        elif actual != expected:
            findings.append({"id": f"AUTHZ-ORACLE-{index + 1}", "classification": "potential_risk", "confidence": "high", "code": "policy_oracle_mismatch", "case_id": safe_identifier(case.get("id", f"CASE-{index + 1}")), "expected": "allow" if expected else "deny", "actual": "allow" if actual else "deny", "matched_role_ids": matched_roles, "message": "Declared policy evaluation disagrees with the provided expected decision; verify the oracle and effective enforcement."})

    if policy.get("tenant_model") == "multi":
        for principal_id, principal in principals.items():
            if not principal.get("tenant_id"):
                continue
            for resource_id, resource in resources.items():
                if not resource.get("tenant_id") or resource.get("tenant_id") == principal.get("tenant_id") or resource.get("public") is True:
                    continue
                for action in all_actions:
                    allowed, matched_roles = decision(principal, action, resource)
                    if allowed:
                        findings.append({"id": f"AUTHZ-CROSS-TENANT-{len(findings) + 1:04d}", "classification": "potential_risk", "confidence": "high", "code": "cross_tenant_access_possible", "principal_id": principal_id, "resource_id": resource_id, "action": action, "matched_role_ids": matched_roles, "message": "The declared policy permits a principal to access another tenant's non-public resource; confirm explicit sharing authorization and non-interference requirements."})

    negative_cases: list[dict[str, Any]] = []
    if generate_cases:
        for principal_id, principal in sorted(principals.items()):
            for resource_id, resource in sorted(resources.items()):
                if principal.get("tenant_id") and resource.get("tenant_id") and principal.get("tenant_id") != resource.get("tenant_id"):
                    negative_cases.append({"id": f"NEG-CROSS-{len(negative_cases) + 1:04d}", "principal_id": principal_id, "resource_id": resource_id, "action": "read", "expected": "deny", "reason": "cross-tenant non-interference"})
                for action in sorted({g.get("action") for gs in grants_by_role.values() for g in gs if isinstance(g.get("action"), str) and g.get("action") != "*"}):
                    actual, _ = decision(principal, action, resource)
                    if not actual:
                        negative_cases.append({"id": f"NEG-PRIV-{len(negative_cases) + 1:04d}", "principal_id": principal_id, "resource_id": resource_id, "action": action, "expected": "deny", "reason": "negative authorization oracle"})

    if errors:
        status = "INCOMPLETE"
    elif any(f.get("code") == "policy_oracle_mismatch" for f in findings):
        status = "FAIL"
    elif gaps or findings:
        status = "INCOMPLETE"
    else:
        status = "PASS"
    return result(status, "Static policy analysis completed; effective runtime enforcement was not measured.", schema_id=SCHEMA_ID, errors=errors, gaps=gaps, findings=findings, evaluation_results=observed, generated_negative_cases=negative_cases, limitations=["This analyzer supports only exact/wildcard action and resource matching, same/any/owner/public tenant scopes, and role inheritance.", "It does not prove application enforcement, cache freshness, revocation consistency, field filtering outside declared grants, or business-level authorization correctness.", "Generated negative cases are test suggestions; they were not executed."])
