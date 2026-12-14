#!/usr/bin/env python3
"""Validate and render normalized application threat models without network access.

This tool checks essential structure and cross-references. Its coverage status is
about declared review coverage; it cannot prove that a model is complete or that
the modeled application is secure.
"""

from __future__ import annotations

import argparse
import functools
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

SCHEMA_ID = "appsec.threat-model/v1"
MAX_INPUT_BYTES = 5 * 1024 * 1024
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
REQUIREMENT_RE = re.compile(r"^ASR-[A-Z]+-[0-9]{3}$")
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "assets" / "schemas" / "threat-model.schema.json"
COLLECTIONS = (
    "systems", "components", "assets", "identities", "threat_actors", "flows",
    "trust_boundaries", "threats", "controls", "assumptions", "residual_risks",
)
REQUIRED_FIELDS = {
    "systems": ("id", "name", "purpose", "external"),
    "components": ("id", "system_id", "name", "component_type", "trust_zone", "exposure", "entry_points", "privileged_operations", "external_dependency"),
    "assets": ("id", "name", "description", "owner_component_ids", "sensitivity"),
    "identities": ("id", "kind", "trust_level", "authority", "lifecycle"),
    "threat_actors": ("id", "description", "capabilities", "motivation"),
    "flows": ("id", "source_component_id", "target_component_id", "data_classes", "protocol", "trust_boundary_ids", "privileged"),
    "trust_boundaries": ("id", "name", "from_trust_zone", "to_trust_zone", "enforcement_points", "assumptions"),
    "threats": ("id", "title", "stride", "actor_ids", "asset_ids", "flow_ids", "scenario", "preconditions", "impact", "priority", "control_disposition", "control_disposition_rationale", "control_ids", "residual_risk_ids"),
    "controls": ("id", "title", "description", "status", "requirement_ids", "verification"),
    "assumptions": ("id", "statement", "owner", "validation_plan", "status", "evidence_refs"),
    "residual_risks": ("id", "description", "affected_asset_ids", "impact", "rationale", "owner", "review_date"),
}
COVERAGE_DIMENSIONS = (
    "assets", "entry_points", "identities", "data_flows", "trust_boundaries",
    "tenant_isolation", "threat_analysis", "controls", "residual_risks",
)


class DuplicateKeyError(ValueError):
    pass


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError
        result[key] = value
    return result


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _append(errors: list[dict[str, str]], code: str, pointer: str, message: str) -> None:
    errors.append({"code": code, "pointer": pointer, "message": message})


@functools.lru_cache(maxsize=1)
def _load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open("r", encoding="utf-8") as handle:
        schema = json.load(handle)
    if schema.get("x-schema-id") != SCHEMA_ID:
        raise RuntimeError("Bundled threat-model schema identifier mismatch")
    return schema


def _json_pointer_child(pointer: str, token: str) -> str:
    escaped = token.replace("~", "~0").replace("/", "~1")
    return f"{pointer}/{escaped}"


def _schema_instance_errors(instance: Any, schema: dict[str, Any], pointer: str = "") -> list[dict[str, str]]:
    """Validate the JSON Schema keyword subset used by the bundled v1 schema."""
    root_schema = _load_schema()
    errors: list[dict[str, str]] = []
    if "$ref" in schema:
        reference = schema["$ref"]
        if not isinstance(reference, str) or not reference.startswith("#/"):
            return [{"code": "unsupported_schema_reference", "pointer": pointer, "message": "Bundled schema has an unsupported reference."}]
        target: Any = root_schema
        for segment in reference[2:].split("/"):
            segment = segment.replace("~1", "/").replace("~0", "~")
            if not isinstance(target, dict) or segment not in target:
                return [{"code": "broken_schema_reference", "pointer": pointer, "message": "Bundled schema contains an unresolved reference."}]
            target = target[segment]
        return _schema_instance_errors(instance, target, pointer)

    expected = schema.get("type")
    if expected == "object" and not isinstance(instance, dict):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected an object."}]
    if expected == "array" and not isinstance(instance, list):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected an array."}]
    if expected == "string" and not isinstance(instance, str):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected a string."}]
    if expected == "boolean" and not isinstance(instance, bool):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected a boolean."}]
    if expected == "integer" and (not isinstance(instance, int) or isinstance(instance, bool)):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected an integer."}]
    if expected == "number" and (not isinstance(instance, (int, float)) or isinstance(instance, bool)):
        return [{"code": "schema_type_mismatch", "pointer": pointer, "message": "Expected a number."}]

    if "const" in schema and instance != schema["const"]:
        errors.append({"code": "schema_const_mismatch", "pointer": pointer, "message": "Value does not match the required constant."})
    if "enum" in schema and instance not in schema["enum"]:
        errors.append({"code": "schema_enum_mismatch", "pointer": pointer, "message": "Value is outside the permitted set."})

    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            errors.append({"code": "schema_min_length", "pointer": pointer, "message": "String is shorter than the schema minimum."})
        pattern = schema.get("pattern")
        if pattern is not None and re.search(pattern, instance) is None:
            errors.append({"code": "schema_pattern_mismatch", "pointer": pointer, "message": "String does not match the required format."})
        if schema.get("format") == "date":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", instance):
                    raise ValueError
                date.fromisoformat(instance)
            except ValueError:
                errors.append({"code": "schema_date_invalid", "pointer": pointer, "message": "Expected an ISO 8601 calendar date."})
        if schema.get("format") == "date-time":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", instance):
                    raise ValueError
                datetime.fromisoformat(instance.replace("Z", "+00:00"))
            except ValueError:
                errors.append({"code": "schema_datetime_invalid", "pointer": pointer, "message": "Expected an ISO 8601 date-time with a timezone."})

    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append({"code": "schema_min_items", "pointer": pointer, "message": "Array has fewer items than the schema minimum."})
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(instance):
                errors.extend(_schema_instance_errors(item, item_schema, _json_pointer_child(pointer, str(index))))

    if isinstance(instance, dict):
        for required in schema.get("required", []):
            if required not in instance:
                errors.append({"code": "schema_required_missing", "pointer": _json_pointer_child(pointer, required), "message": "Required field is missing."})
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in instance:
                if key not in properties:
                    errors.append({"code": "schema_additional_property", "pointer": _json_pointer_child(pointer, str(key)), "message": "Property is not declared by the v1 schema."})
        for key, child_schema in properties.items():
            if key in instance and isinstance(child_schema, dict):
                errors.extend(_schema_instance_errors(instance[key], child_schema, _json_pointer_child(pointer, key)))
    return errors[:200]


def validate_model(model: Any) -> dict[str, Any]:
    """Return deterministic structural errors and declared coverage gaps.

    Values from the model are never copied into diagnostic text. Paths identify
    fields only, which keeps errors safe if input contains secrets or PII.
    """
    errors: list[dict[str, str]] = []
    gaps: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    if not isinstance(model, dict):
        _append(errors, "root_not_object", "", "Model root must be a JSON object.")
        return _result(errors, gaps, warnings)

    try:
        errors.extend(_schema_instance_errors(model, _load_schema()))
    except (OSError, json.JSONDecodeError, RuntimeError):
        _append(errors, "bundled_schema_unavailable", "", "Bundled threat-model schema is unavailable or inconsistent.")

    if model.get("schema_id") != SCHEMA_ID:
        _append(errors, "unsupported_schema_id", "/schema_id", "Expected schema identifier appsec.threat-model/v1.")

    metadata = model.get("metadata")
    required_meta = ("model_id", "title", "revision", "created_at", "owner", "system_context", "scope_in", "scope_out", "tenant_model")
    if not isinstance(metadata, dict):
        _append(errors, "metadata_not_object", "/metadata", "Metadata must be an object.")
        metadata = {}
    for field in required_meta:
        if field not in metadata:
            _append(errors, "missing_required_field", f"/metadata/{field}", "Required field is missing.")
    for field in ("model_id", "title", "revision", "owner", "system_context"):
        if field in metadata and not _is_nonempty_string(metadata[field]):
            _append(errors, "invalid_field_type", f"/metadata/{field}", "Expected a non-empty string.")
    for field in ("scope_in", "scope_out"):
        if field in metadata and not isinstance(metadata[field], list):
            _append(errors, "invalid_field_type", f"/metadata/{field}", "Expected an array.")
    tenant_model = metadata.get("tenant_model")
    if tenant_model not in ("single", "multi", "unknown"):
        _append(errors, "invalid_tenant_model", "/metadata/tenant_model", "Tenant model must be single, multi, or unknown.")

    collections: dict[str, list[dict[str, Any]]] = {}
    ids_by_collection: dict[str, set[str]] = {}
    for collection in COLLECTIONS:
        rows = model.get(collection)
        if not isinstance(rows, list):
            _append(errors, "collection_not_array", f"/{collection}", "Expected an array.")
            collections[collection] = []
            ids_by_collection[collection] = set()
            continue
        collections[collection] = []
        ids: set[str] = set()
        for index, row in enumerate(rows):
            pointer = f"/{collection}/{index}"
            if not isinstance(row, dict):
                _append(errors, "entity_not_object", pointer, "Entity must be an object.")
                continue
            collections[collection].append(row)
            for field in REQUIRED_FIELDS[collection]:
                if field not in row:
                    _append(errors, "missing_required_field", f"{pointer}/{field}", "Required field is missing.")
            entity_id = row.get("id")
            if not isinstance(entity_id, str) or not ID_RE.fullmatch(entity_id):
                if "id" in row:
                    _append(errors, "invalid_id", f"{pointer}/id", "ID does not match the v1 identifier format.")
                continue
            if entity_id in ids:
                _append(errors, "duplicate_id", f"{pointer}/id", "Identifier is duplicated in its collection.")
            ids.add(entity_id)
        ids_by_collection[collection] = ids

    for collection in ("systems", "components", "assets"):
        if not collections[collection]:
            gaps.append({"code": f"empty_{collection}", "pointer": f"/{collection}", "message": f"No {collection.replace('_', ' ')} are modeled; declared completeness cannot be assumed."})

    def check_ref(value: Any, collection: str, pointer: str, *, optional: bool = False) -> bool:
        if optional and value is None:
            return True
        if not isinstance(value, str) or value not in ids_by_collection.get(collection, set()):
            _append(errors, "unresolved_reference", pointer, f"Reference must resolve to an ID in {collection}.")
            return False
        return True

    for index, row in enumerate(collections["components"]):
        p = f"/components/{index}"
        if "system_id" in row:
            check_ref(row["system_id"], "systems", f"{p}/system_id")
        for field in ("entry_points", "privileged_operations"):
            if field in row and not isinstance(row[field], list):
                _append(errors, "invalid_field_type", f"{p}/{field}", "Expected an array.")

    component_by_id = {row.get("id"): row for row in collections["components"] if isinstance(row.get("id"), str)}
    boundary_by_id = {row.get("id"): row for row in collections["trust_boundaries"] if isinstance(row.get("id"), str)}
    for index, row in enumerate(collections["assets"]):
        p = f"/assets/{index}"
        refs = row.get("owner_component_ids")
        if not isinstance(refs, list):
            _append(errors, "invalid_field_type", f"{p}/owner_component_ids", "Expected an array of component IDs.")
        else:
            for ref_index, ref in enumerate(refs):
                check_ref(ref, "components", f"{p}/owner_component_ids/{ref_index}")

    for index, row in enumerate(collections["flows"]):
        p = f"/flows/{index}"
        source = row.get("source_component_id")
        target = row.get("target_component_id")
        source_ok = check_ref(source, "components", f"{p}/source_component_id") if "source_component_id" in row else False
        target_ok = check_ref(target, "components", f"{p}/target_component_id") if "target_component_id" in row else False
        if "identity_id" in row:
            check_ref(row["identity_id"], "identities", f"{p}/identity_id", optional=True)
        boundary_refs = row.get("trust_boundary_ids")
        if not isinstance(boundary_refs, list):
            _append(errors, "invalid_field_type", f"{p}/trust_boundary_ids", "Expected an array of trust-boundary IDs.")
            boundary_refs = []
        for ref_index, ref in enumerate(boundary_refs):
            check_ref(ref, "trust_boundaries", f"{p}/trust_boundary_ids/{ref_index}")
        tenant_scope = row.get("tenant_scope")
        if tenant_model == "multi" and tenant_scope in (None, "unknown"):
            gaps.append({"code": "flow_tenant_scope_unknown", "pointer": f"{p}/tenant_scope", "message": "Multi-tenant flow needs an explicit tenant scope; unknown scope remains an evidence gap."})
        tenant_boundary_ids = {
            boundary_id for boundary_id, boundary in boundary_by_id.items()
            if boundary.get("boundary_type") == "tenant_partition"
        }
        declared_tenant_boundaries = set(ref for ref in boundary_refs if isinstance(ref, str)) & tenant_boundary_ids
        if tenant_scope in ("same_tenant", "cross_tenant", "tenant_switch") and not declared_tenant_boundaries:
            _append(errors, "tenant_boundary_missing", f"{p}/trust_boundary_ids", "Tenant-scoped flow must reference an explicit tenant-partition boundary.")
        if source_ok and target_ok and source in component_by_id and target in component_by_id:
            source_zone = component_by_id[source].get("trust_zone")
            target_zone = component_by_id[target].get("trust_zone")
            if isinstance(source_zone, str) and isinstance(target_zone, str) and source_zone != target_zone:
                matching = {
                    boundary_id for boundary_id, boundary in boundary_by_id.items()
                    if boundary.get("boundary_type", "trust_zone") == "trust_zone"
                    and {boundary.get("from_trust_zone"), boundary.get("to_trust_zone")} == {source_zone, target_zone}
                }
                declared = set(ref for ref in boundary_refs if isinstance(ref, str))
                if not matching:
                    _append(errors, "boundary_not_modeled", p, "Endpoint trust zones differ but no boundary models that zone pair.")
                elif not declared:
                    _append(errors, "flow_missing_boundary", f"{p}/trust_boundary_ids", "Cross-zone flow must declare its trust boundary.")
                elif not (matching & declared):
                    _append(errors, "flow_boundary_mismatch", f"{p}/trust_boundary_ids", "Declared boundary does not connect the endpoint trust zones.")
            elif source_zone == target_zone and boundary_refs:
                if any(boundary_by_id.get(ref, {}).get("boundary_type") != "tenant_partition" for ref in boundary_refs if isinstance(ref, str)):
                    _append(errors, "flow_boundary_without_zone_change", f"{p}/trust_boundary_ids", "Same-zone flow may reference a tenant-partition boundary, not a zone-change boundary.")

    known_zones = {row.get("trust_zone") for row in collections["components"] if isinstance(row.get("trust_zone"), str)}
    for index, row in enumerate(collections["trust_boundaries"]):
        p = f"/trust_boundaries/{index}"
        for field in ("from_trust_zone", "to_trust_zone"):
            zone = row.get(field)
            if isinstance(zone, str) and zone not in known_zones:
                _append(errors, "boundary_unknown_zone", f"{p}/{field}", "Boundary references a trust zone with no modeled component.")
        boundary_type = row.get("boundary_type", "trust_zone")
        if row.get("from_trust_zone") == row.get("to_trust_zone") and row.get("from_trust_zone") is not None and boundary_type != "tenant_partition":
            _append(errors, "boundary_same_zone", p, "A trust boundary must connect distinct trust zones.")
        if boundary_type == "tenant_partition":
            from_partition, to_partition = row.get("from_partition"), row.get("to_partition")
            if not _is_nonempty_string(from_partition) or not _is_nonempty_string(to_partition) or from_partition == to_partition:
                _append(errors, "tenant_partition_endpoints_missing", p, "Tenant-partition boundary must name distinct source and target partition semantics.")
            if not row.get("enforcement_points"):
                _append(errors, "tenant_partition_enforcement_missing", f"{p}/enforcement_points", "Tenant-partition boundary must identify an effective enforcement point.")

    controls_by_id = {row.get("id"): row for row in collections["controls"] if isinstance(row.get("id"), str)}
    for index, row in enumerate(collections["threats"]):
        p = f"/threats/{index}"
        for field, collection in (("actor_ids", "threat_actors"), ("asset_ids", "assets"), ("flow_ids", "flows"), ("control_ids", "controls"), ("residual_risk_ids", "residual_risks")):
            refs = row.get(field)
            if not isinstance(refs, list):
                _append(errors, "invalid_field_type", f"{p}/{field}", "Expected an array of IDs.")
                continue
            for ref_index, ref in enumerate(refs):
                check_ref(ref, collection, f"{p}/{field}/{ref_index}")
        if not row.get("asset_ids") and not row.get("flow_ids"):
            _append(errors, "threat_without_target", p, "Threat must relate to at least one asset or data flow.")
        if row.get("control_disposition") in ("accepted", "unmitigated") and not row.get("residual_risk_ids"):
            _append(errors, "threat_without_residual_risk", f"{p}/residual_risk_ids", "Accepted or unmitigated threat must link a residual risk.")
        if row.get("control_disposition") == "implemented" and not row.get("control_ids"):
            _append(errors, "implemented_without_control", f"{p}/control_ids", "Implemented disposition must identify at least one control.")
        if row.get("control_disposition") == "implemented":
            for control_index, control_id in enumerate(row.get("control_ids", [])):
                control = controls_by_id.get(control_id)
                if control is not None and control.get("status") != "implemented":
                    _append(errors, "threat_control_status_conflict", f"{p}/control_ids/{control_index}", "Implemented threat disposition references a control not marked implemented.")
        if row.get("control_disposition") == "planned" and not row.get("control_ids"):
            gaps.append({"code": "planned_control_unidentified", "pointer": f"{p}/control_ids", "message": "A planned disposition has no linked planned control."})
        if row.get("priority") == "undetermined":
            gaps.append({"code": "threat_priority_undetermined", "pointer": f"{p}/priority", "message": "Threat priority has not been determined."})

    for index, row in enumerate(collections["controls"]):
        p = f"/controls/{index}"
        reqs = row.get("requirement_ids")
        if not isinstance(reqs, list):
            _append(errors, "invalid_field_type", f"{p}/requirement_ids", "Expected an array of requirement IDs.")
        else:
            for req_index, req_id in enumerate(reqs):
                if not isinstance(req_id, str) or not REQUIREMENT_RE.fullmatch(req_id):
                    _append(errors, "invalid_requirement_id", f"{p}/requirement_ids/{req_index}", "Requirement reference must match ASR-{DOMAIN}-{NNN}.")
        verification = row.get("verification")
        if not isinstance(verification, dict):
            _append(errors, "invalid_field_type", f"{p}/verification", "Verification must be an object.")
            continue
        evidence = verification.get("evidence")
        if not isinstance(evidence, list):
            _append(errors, "invalid_field_type", f"{p}/verification/evidence", "Evidence must be an array.")
        elif verification.get("state") == "verified" and not evidence:
            gaps.append({"code": "verified_control_without_evidence", "pointer": f"{p}/verification/evidence", "message": "Control is marked verified but has no evidence record."})
        if verification.get("state") != "verified":
            gaps.append({"code": "control_not_verified", "pointer": f"{p}/verification/state", "message": "Control verification is not established."})

    for index, row in enumerate(collections["assumptions"]):
        if row.get("status") != "validated":
            gaps.append({"code": "assumption_unresolved", "pointer": f"/assumptions/{index}/status", "message": "Assumption is not validated; dependent conclusions remain conditional."})

    for index, row in enumerate(collections["residual_risks"]):
        p = f"/residual_risks/{index}"
        refs = row.get("affected_asset_ids")
        if not isinstance(refs, list):
            _append(errors, "invalid_field_type", f"{p}/affected_asset_ids", "Expected an array of asset IDs.")
        else:
            for ref_index, ref in enumerate(refs):
                check_ref(ref, "assets", f"{p}/affected_asset_ids/{ref_index}")
        review_date = row.get("review_date")
        if isinstance(review_date, str):
            try:
                if date.fromisoformat(review_date) < date.today():
                    gaps.append({"code": "residual_risk_review_overdue", "pointer": f"{p}/review_date", "message": "Residual risk review date has passed."})
            except ValueError:
                _append(errors, "invalid_date", f"{p}/review_date", "Review date must be an ISO 8601 calendar date.")

    coverage = model.get("coverage")
    if not isinstance(coverage, dict):
        _append(errors, "coverage_not_object", "/coverage", "Coverage declaration must be an object.")
        coverage = {}
    for dimension in COVERAGE_DIMENSIONS:
        pointer = f"/coverage/{dimension}"
        item = coverage.get(dimension)
        if not isinstance(item, dict):
            gaps.append({"code": "coverage_not_declared", "pointer": pointer, "message": "Coverage status and evidence have not been declared."})
            continue
        status = item.get("status")
        if status not in ("complete", "incomplete", "not_applicable", "unknown"):
            _append(errors, "invalid_coverage_status", f"{pointer}/status", "Coverage status is invalid or missing.")
            continue
        rationale = item.get("rationale")
        if not _is_nonempty_string(rationale):
            _append(errors, "coverage_rationale_missing", f"{pointer}/rationale", "Coverage status requires a rationale.")
        evidence_refs = item.get("evidence_refs")
        if not isinstance(evidence_refs, list):
            _append(errors, "invalid_field_type", f"{pointer}/evidence_refs", "Expected an array of evidence references.")
            evidence_refs = []
        if status in ("incomplete", "unknown"):
            gaps.append({"code": f"coverage_{status}", "pointer": f"{pointer}/status", "message": "Declared coverage is incomplete or unknown."})
        elif status == "complete" and not evidence_refs:
            gaps.append({"code": "coverage_without_evidence", "pointer": f"{pointer}/evidence_refs", "message": "Coverage is declared complete without evidence references."})
        elif status == "not_applicable" and not _is_nonempty_string(rationale):
            gaps.append({"code": "not_applicable_without_rationale", "pointer": f"{pointer}/rationale", "message": "Not-applicable scope requires a rationale."})
    tenant_coverage = coverage.get("tenant_isolation") if isinstance(coverage, dict) else None
    if tenant_model == "multi" and isinstance(tenant_coverage, dict) and tenant_coverage.get("status") == "not_applicable":
        _append(errors, "tenant_coverage_conflict", "/coverage/tenant_isolation", "A multi-tenant system cannot mark tenant-isolation analysis not applicable.")
    if tenant_model == "unknown":
        gaps.append({"code": "tenant_model_unknown", "pointer": "/metadata/tenant_model", "message": "Tenant model is unknown; the assessment cannot conclude whether isolation applies."})

    # Stable ordering makes the result diffable and reliable for automation.
    errors.sort(key=lambda item: (item["pointer"], item["code"], item["message"]))
    gaps.sort(key=lambda item: (item["pointer"], item["code"], item["message"]))
    if not errors:
        warnings.append({"code": "completeness_not_proven", "pointer": "", "message": "An internally consistent model cannot establish that all real assets, threats, controls, or assumptions were discovered."})
    return _result(errors, gaps, warnings)


def _result(errors: list[dict[str, str]], gaps: list[dict[str, str]], warnings: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "validation": "invalid" if errors else "valid",
        "schema_id": SCHEMA_ID,
        "completeness": "incomplete" if gaps else "declared_complete_unverified",
        "errors": errors,
        "coverage_gaps": gaps,
        "warnings": warnings,
        "assurance_note": "This tool checks modeled structure and declared coverage. It does not prove threat-model completeness, control effectiveness, exploitability, or application security.",
    }


def render_diagram(model: dict[str, Any]) -> str:
    """Render a Mermaid data-flow view using only model identifiers as labels."""
    zones: dict[str, list[dict[str, Any]]] = {}
    for component in model.get("components", []):
        zones.setdefault(str(component.get("trust_zone", "unknown")), []).append(component)
    zone_names = {zone: f"ZONE{index}" for index, zone in enumerate(sorted(zones), start=1)}
    component_names = {row["id"]: f"C{index}" for index, row in enumerate(model.get("components", []), start=1)}
    lines = ["flowchart LR"]
    for zone in sorted(zones):
        zone_node = zone_names[zone]
        lines.append(f'  subgraph {zone_node}["Trust zone {zone_node}"]')
        for component in zones[zone]:
            component_node = component_names.get(component.get("id"))
            if component_node:
                # IDs are constrained to a conservative alphabet by the schema.
                lines.append(f'    {component_node}["{component["id"]}"]')
        lines.append("  end")
    boundary_by_id = {row.get("id"): row for row in model.get("trust_boundaries", [])}
    for flow_index, flow in enumerate(model.get("flows", []), start=1):
        source = component_names.get(flow.get("source_component_id"))
        target = component_names.get(flow.get("target_component_id"))
        if not source or not target:
            continue
        declared = ",".join(ref for ref in flow.get("trust_boundary_ids", []) if ref in boundary_by_id)
        boundary_label = f"; boundary {declared}" if declared else ""
        lines.append(f"  {source} -->|flow F{flow_index}{boundary_label}| {target}")
    return "\n".join(lines) + "\n"


def render_traceability_matrix(model: dict[str, Any]) -> str:
    """Render threat-to-asset/flow/control/risk references as a Markdown matrix."""
    flow_by_id = {row.get("id"): row for row in model.get("flows", []) if isinstance(row, dict)}
    lines = [
        "| Threat | STRIDE | Assets | Flows | Tenant scope | Disposition | Controls | Residual risks |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for threat in model.get("threats", []):
        flow_ids = threat.get("flow_ids", [])
        tenant_scopes = sorted({str(flow_by_id[flow_id].get("tenant_scope", "unknown")) for flow_id in flow_ids if flow_id in flow_by_id})
        cells = (
            threat.get("id", ""), threat.get("stride", ""),
            ", ".join(threat.get("asset_ids", [])), ", ".join(flow_ids), ", ".join(tenant_scopes),
            threat.get("control_disposition", ""), ", ".join(threat.get("control_ids", [])),
            ", ".join(threat.get("residual_risk_ids", [])),
        )
        safe_cells = [str(cell).replace("|", "\\|").replace("\r", " ").replace("\n", " ") for cell in cells]
        lines.append("| " + " | ".join(safe_cells) + " |")
    return "\n".join(lines) + "\n"


def _read_input(path: str) -> tuple[Any | None, str | None]:
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        else:
            with open(path, "rb") as handle:
                raw = handle.read(MAX_INPUT_BYTES + 1)
    except OSError:
        return None, "Unable to read input file."
    if len(raw) > MAX_INPUT_BYTES:
        return None, "Input exceeds the 5 MiB limit."
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicate_keys), None
    except DuplicateKeyError:
        return None, "Input contains a duplicate JSON object key; values were omitted."
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        return None, "Input is not valid UTF-8 JSON; values were omitted."


def main(argv: list[str] | None = None) -> int:
    class StructuredArgumentParser(argparse.ArgumentParser):
        def error(self, message: str) -> None:
            del message  # argparse details may echo arbitrary caller-supplied text.
            result = _result([{"code": "invalid_cli_arguments", "pointer": "", "message": "Invalid command-line arguments."}], [], [])
            print(json.dumps(result, indent=2, ensure_ascii=False))
            raise SystemExit(2)

    parser = StructuredArgumentParser(description="Validate an application-security threat model offline.")
    parser.add_argument("input", help="JSON model path, or - to read standard input")
    parser.add_argument("--render", action="store_true", help="include Mermaid DFD and traceability matrix in JSON output")
    args = parser.parse_args(argv)
    model, read_error = _read_input(args.input)
    if read_error:
        result = _result([{"code": "invalid_input", "pointer": "", "message": read_error}], [], [])
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 2
    result = validate_model(model)
    if args.render and result["validation"] == "valid" and isinstance(model, dict):
        result["artifacts"] = {"mermaid_dfd": render_diagram(model), "traceability_matrix_markdown": render_traceability_matrix(model)}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["validation"] == "invalid" else 0


if __name__ == "__main__":
    raise SystemExit(main())
