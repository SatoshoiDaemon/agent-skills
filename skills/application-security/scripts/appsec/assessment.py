"""Requirement coverage, exceptions, normalized assessments and security gates."""

from __future__ import annotations

import json
import hashlib
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from .common import BASE, parse_date, parse_datetime, result, safe_identifier
from .schema import validate

FINDING_SCHEMA = BASE / "assets/schemas/finding.schema.json"
ASSESSMENT_SCHEMA = BASE / "assets/schemas/assessment.schema.json"
EXCEPTION_SCHEMA = BASE / "assets/schemas/exception.schema.json"
REQUIREMENT_SCHEMA = BASE / "assets/schemas/requirement.schema.json"
REQUIREMENT_REGISTRY = BASE / "assets/requirements/requirements.json"
INVARIANT_REGISTRY = BASE / "assets/invariants/invariants.json"
ASVS_ID_INDEX = BASE / "assets/requirements/asvs-5.0.0-id-index.json"
ASVS_SOURCE_SHA256 = "bcdbec214d70abcfad9284a31d4f9e5134305831d628aad3aa85d7e26626cb35"
ASVS_INDEX_SHA256 = "0f89f6e677df1d120193d99351ae5eb721641612c171b19b17d426575e0db3ce"
MAX_EVIDENCE_ARTIFACT_BYTES = 5 * 1024 * 1024
MAX_CLOCK_SKEW = timedelta(minutes=5)


def _load_asvs_id_index() -> dict[str, int] | None:
    try:
        index = json.loads(ASVS_ID_INDEX.read_text(encoding="utf-8"))
        controls = index["controls"]
        if (
            index.get("schema_id") != "appsec.asvs-id-index/v1"
            or index.get("version") != "5.0.0"
            or index.get("source_sha256") != ASVS_SOURCE_SHA256
            or index.get("index_sha256") != ASVS_INDEX_SHA256
            or not isinstance(controls, list)
            or len(controls) != 345
        ):
            return None
        actual_index_hash = hashlib.sha256(json.dumps(controls, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
        if actual_index_hash != ASVS_INDEX_SHA256:
            return None
        result: dict[str, int] = {}
        for row in controls:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row.get("level") not in (1, 2, 3):
                return None
            if re.fullmatch(r"v5\.0\.0-\d+\.\d+\.\d+", row["id"]) is None or row["id"] in result:
                return None
            result[row["id"]] = row["level"]
        return result
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None


def validate_requirements(registry: Any) -> dict[str, Any]:
    if not isinstance(registry, dict) or registry.get("schema_id") != "appsec.requirements/v1":
        return result("INCOMPLETE", "Requirement registry is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.requirements/v1."}])
    rows = registry.get("requirements")
    if not isinstance(rows, list):
        return result("INCOMPLETE", "Requirement registry does not contain a requirements array.", errors=[{"code": "requirements_not_array", "pointer": "/requirements", "message": "Expected an array."}])
    ids: set[str] = set()
    errors: list[dict[str, str]] = []
    schema = json.loads(REQUIREMENT_SCHEMA.read_text(encoding="utf-8"))
    for index, row in enumerate(rows):
        for error in validate(row, REQUIREMENT_SCHEMA):
            errors.append({"code": error["code"], "pointer": f"/requirements/{index}{error['pointer']}", "message": error["message"]})
        if not isinstance(row, dict):
            continue
        requirement_id = row.get("id")
        if isinstance(requirement_id, str):
            if requirement_id in ids:
                errors.append({"code": "duplicate_requirement_id", "pointer": f"/requirements/{index}/id", "message": "Requirement identifiers must be globally unique."})
            ids.add(requirement_id)
            if row.get("source_document") != "assets/requirements/requirements.json":
                source = (BASE / str(row.get("source_document", ""))).resolve()
                if not source.is_relative_to(BASE.resolve()) or not source.is_file():
                    errors.append({"code": "source_document_missing", "pointer": f"/requirements/{index}/source_document", "message": "Requirement source document does not resolve within the skill."})
        force = row.get("normative_level")
        statement = row.get("statement", "")
        if force in ("MUST", "MUST NOT") and not re.search(r"\bMUST(?: NOT)?\b", statement):
            errors.append({"code": "normative_keyword_missing", "pointer": f"/requirements/{index}/statement", "message": "Mandatory requirement lacks uppercase RFC 2119 keyword."})
    status = "FAIL" if errors else "PASS"
    return result(status, "Requirement records were checked against the local v1 contract.", schema_id=registry.get("schema_id"), requirement_count=len(rows), unique_identifier_count=len(ids), errors=errors, limitations=["This validates record shape and local source paths, not the truth or applicability of normative interpretations."])


def validate_asvs_coverage(coverage: Any) -> dict[str, Any]:
    if not isinstance(coverage, dict) or coverage.get("schema_id") != "appsec.asvs-coverage/v1":
        return result("INCOMPLETE", "ASVS coverage input is missing or unsupported.", errors=[{"code": "unsupported_schema_id", "message": "Expected appsec.asvs-coverage/v1."}])
    errors: list[dict[str, str]] = []
    gaps: list[dict[str, str]] = []
    failures: list[dict[str, str]] = []
    asvs_controls = _load_asvs_id_index()
    if asvs_controls is None:
        errors.append({"code": "asvs_id_index_invalid", "pointer": "/controls", "message": "The pinned local ASVS 5.0.0 identifier index could not be validated."})
    assessed_at = coverage.get("assessed_at")
    assessed_time = parse_datetime(assessed_at)
    if assessed_time is None:
        gaps.append({"code": "assessment_time_missing", "pointer": "/assessed_at", "message": "A valid assessment timestamp is required."})
    elif assessed_time > datetime.now(timezone.utc) + MAX_CLOCK_SKEW:
        gaps.append({"code": "assessment_time_in_future", "pointer": "/assessed_at", "message": "Assessment time is more than the documented clock-skew tolerance in the future."})
    if coverage.get("version") != "5.0.0":
        errors.append({"code": "unsupported_asvs_version", "pointer": "/version", "message": "This bundled coverage contract currently accepts version 5.0.0 only."})
    declared_level = coverage.get("level")
    if type(declared_level) is not int or declared_level not in (1, 2, 3):
        errors.append({"code": "invalid_asvs_level", "pointer": "/level", "message": "Select an explicit ASVS verification level from 1 through 3."})
    controls = coverage.get("controls")
    if not isinstance(controls, list) or not controls:
        gaps.append({"code": "no_selected_controls", "pointer": "/controls", "message": "No denominator was declared; coverage cannot be calculated."})
        controls = []
    seen: set[str] = set()
    verified = 0
    applicable = 0
    for index, control in enumerate(controls):
        pointer = f"/controls/{index}"
        if not isinstance(control, dict):
            errors.append({"code": "control_not_object", "pointer": pointer, "message": "Control record must be an object."})
            continue
        identifier = control.get("id")
        if not isinstance(identifier, str) or re.fullmatch(r"v5\.0\.0-\d+\.\d+\.\d+", identifier) is None:
            errors.append({"code": "invalid_asvs_id", "pointer": f"{pointer}/id", "message": "ASVS ID must be version-qualified as v5.0.0-X.Y.Z."})
            continue
        if identifier in seen:
            errors.append({"code": "duplicate_asvs_id", "pointer": f"{pointer}/id", "message": "ASVS control is duplicated."})
        seen.add(identifier)
        if asvs_controls is not None and identifier not in asvs_controls:
            errors.append({"code": "unknown_asvs_id", "pointer": f"{pointer}/id", "message": "ASVS control ID is not present in the pinned official 5.0.0 release index."})
            continue
        if asvs_controls is not None and type(declared_level) is int and asvs_controls[identifier] > declared_level:
            errors.append({"code": "asvs_control_above_declared_level", "pointer": f"{pointer}/id", "message": "Selected control's indexed verification level exceeds the declared assessment level."})
        applies = control.get("applicability")
        status = control.get("status")
        evidence = control.get("evidence", [])
        if applies not in ("applicable", "not_applicable"):
            errors.append({"code": "applicability_missing", "pointer": f"{pointer}/applicability", "message": "Declare applicability explicitly."})
        if status not in ("verified", "failed", "missing", "blocked", "not_applicable"):
            errors.append({"code": "status_invalid", "pointer": f"{pointer}/status", "message": "Control status is invalid."})
        if applies == "not_applicable":
            if status != "not_applicable" or not isinstance(control.get("rationale"), str) or not control["rationale"].strip():
                errors.append({"code": "not_applicable_unjustified", "pointer": pointer, "message": "Not-applicable controls require status not_applicable and a rationale."})
            continue
        applicable += 1
        if not isinstance(evidence, list):
            evidence = []
        if status == "verified":
            if not evidence:
                gaps.append({"code": "verified_without_evidence", "pointer": f"{pointer}/evidence", "message": "Verified status has no evidence record."})
            else:
                evidence_valid = True
                for evidence_index, item in enumerate(evidence):
                    item_errors = _evidence_freshness_errors(item, assessed_at=assessed_at, scope=coverage.get("scope", []))
                    if item_errors:
                        evidence_valid = False
                        gaps.extend({"code": code, "pointer": f"{pointer}/evidence/{evidence_index}", "message": "Evidence is missing required fields, outside the declared scope, future-dated, stale, or expired."} for code in item_errors)
                if evidence_valid:
                    verified += 1
        elif status == "failed":
            evidence_errors = [code for item in evidence if isinstance(evidence, list) for code in _evidence_freshness_errors(item, assessed_at=assessed_at, scope=coverage.get("scope", []))]
            if evidence and not evidence_errors:
                failures.append({"id": identifier, "message": "A selected applicable ASVS control is recorded failed."})
            else:
                gaps.append({"code": "failure_without_current_evidence", "pointer": f"{pointer}/evidence", "message": "A failed result has no complete, in-scope evidence inside its declared validity period."})
        else:
            gaps.append({"code": f"control_{status or 'status_missing'}", "pointer": f"{pointer}/status", "message": "Applicable control is not verified."})
    status = "FAIL" if errors or failures else "INCOMPLETE" if gaps else "PASS"
    return result(status, "Selected ASVS controls were assessed; coverage is limited to the declared denominator and scope.", assessment_id=safe_identifier(coverage.get("assessment_id")), target=safe_identifier(coverage.get("target")), version=coverage.get("version"), level=coverage.get("level"), selected_control_count=len(controls), indexed_control_count=len(asvs_controls) if asvs_controls is not None else 0, applicable_control_count=applicable, verified_control_count=verified, verified_fraction=(verified / applicable if applicable else None), failures=failures, gaps=gaps, errors=errors, limitations=["A selected-control denominator does not imply coverage of every applicable ASVS control.", "The declared ASVS level constrains selected controls to controls assigned at that level or lower in the pinned release index.", "The local index confirms identifier membership and level in the pinned official release; it does not decide applicability or verify the text/control implementation.", "Declared scope and per-evidence freshness limits are checked. Artifact authenticity, evidence truth and implementation are not verified by this command."])


def _exception_semantics(exc: dict[str, Any], assessment: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if exc.get("assessment_id") != assessment.get("assessment_id"):
        errors.append("assessment identifier does not match")
    if exc.get("target") != assessment.get("target"):
        errors.append("target scope does not exactly match")
    if exc.get("scope") not in assessment.get("scope", []):
        errors.append("exception scope does not match a declared assessment scope")
    if not (exc.get("requirement_ids") or exc.get("invariant_ids") or exc.get("finding_ids")):
        errors.append("no requirement, invariant, or finding is covered")
    for field in ("scope", "rationale", "owner", "residual_risk", "approved_by"):
        if not isinstance(exc.get(field), str) or not exc[field].strip():
            errors.append(f"{field.replace('_', ' ')} is blank")
    for field in ("compensating_controls", "authorization_evidence"):
        values = exc.get(field)
        if not isinstance(values, list) or not values or any(not isinstance(value, str) or not value.strip() for value in values):
            errors.append(f"{field.replace('_', ' ')} is blank or incomplete")
    requirement_values = exc.get("requirement_ids") if isinstance(exc.get("requirement_ids"), list) else []
    invariant_values = exc.get("invariant_ids") if isinstance(exc.get("invariant_ids"), list) else []
    finding_values = exc.get("finding_ids") if isinstance(exc.get("finding_ids"), list) else []
    _, known_requirements, known_invariants, known_asvs_ids = _known_baseline_ids()
    if any(not isinstance(value, str) or (value not in known_requirements and value not in known_asvs_ids) for value in requirement_values):
        errors.append("unknown requirement ID")
    if any(not isinstance(value, str) or value not in known_invariants for value in invariant_values):
        errors.append("unknown invariant ID")
    declared_finding_ids = {row.get("id") for row in assessment.get("findings", []) if isinstance(row, dict)}
    if any(not isinstance(value, str) or value not in declared_finding_ids for value in finding_values):
        errors.append("unknown finding ID")
    if exc.get("status") != "approved":
        errors.append("exception is not approved")
    today = date.today()
    created = parse_date(exc.get("created_at"))
    review = parse_date(exc.get("review_by"))
    expires = parse_date(exc.get("expires_at"))
    if not created or not review or not expires:
        errors.append("exception dates are invalid")
    else:
        if created > today:
            errors.append("creation date is in the future")
        if review < today:
            errors.append("review date is overdue")
        if expires < today:
            errors.append("exception has expired")
        if review > expires:
            errors.append("review date is after expiry")
    if not exc.get("authorization_evidence"):
        errors.append("approval evidence is missing")
    if not exc.get("owner") or not exc.get("approved_by"):
        errors.append("accountable owner or approver is missing")
    return errors


def check_exceptions(payload: Any) -> dict[str, Any]:
    rows = payload if isinstance(payload, list) else [payload] if isinstance(payload, dict) else None
    if rows is None:
        return result("INCOMPLETE", "Exception input must be an object or array.", errors=[{"code": "invalid_input", "message": "Expected an exception object or array."}], exceptions=[])
    errors: list[dict[str, Any]] = []
    checked: list[dict[str, Any]] = []
    for index, exc in enumerate(rows):
        schema_errors = validate(exc, EXCEPTION_SCHEMA)
        semantic = _exception_semantics(exc, {"assessment_id": exc.get("assessment_id"), "target": exc.get("target")}) if isinstance(exc, dict) else ["exception is not an object"]
        # Standalone validation checks approval lifecycle and required fields, but the target/assessment binding is checked by the gate.
        semantic = [item for item in semantic if item not in ("assessment identifier does not match", "target scope does not exactly match", "exception scope does not match a declared assessment scope", "unknown finding ID")]
        checked.append({"index": index, "id": safe_identifier(exc.get("id") if isinstance(exc, dict) else None), "schema_valid": not schema_errors, "lifecycle_valid": not semantic, "errors": [e["code"] for e in schema_errors] + semantic})
        if schema_errors or semantic:
            errors.append({"index": index, "id": safe_identifier(exc.get("id") if isinstance(exc, dict) else None), "schema_errors": schema_errors, "lifecycle_errors": semantic})
    status = "PASS" if not errors else "INCOMPLETE"
    return result(status, "Exception shape and time-bounded approval metadata checked; approver authority and scope appropriateness remain external evidence.", exceptions=checked, errors=errors, limitations=["This tool cannot prove that an approver had delegated authority or that compensating controls are effective.", "Gate evaluation additionally binds an exception to the exact assessment ID, target, and finding/requirement/invariant."])


def _known_baseline_ids() -> tuple[str | None, set[str], set[str], set[str]]:
    try:
        requirements = json.loads(REQUIREMENT_REGISTRY.read_text(encoding="utf-8"))
        invariants = json.loads(INVARIANT_REGISTRY.read_text(encoding="utf-8"))
        asvs_controls = _load_asvs_id_index()
        requirement_ids = {row["id"] for row in requirements["requirements"]}
        invariant_ids = {row["id"] for row in invariants["invariants"]}
        version = requirements.get("version")
        if not isinstance(version, str) or invariants.get("version") != version or len(requirement_ids) != len(requirements["requirements"]) or not invariant_ids or asvs_controls is None:
            raise ValueError
        return version, requirement_ids, invariant_ids, set(asvs_controls)
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None, set(), set(), set()


def _artifact_error(artifact: Any, source_root: Path) -> str | None:
    """Confirm a bounded, repository-local evidence artifact matches its declared digest."""
    if not isinstance(artifact, dict):
        return "evidence_artifact_missing"
    raw_path = artifact.get("path")
    digest = artifact.get("sha256")
    if not isinstance(raw_path, str) or not isinstance(digest, str) or re.fullmatch(r"[a-f0-9]{64}", digest) is None:
        return "evidence_artifact_invalid"
    relative = PurePosixPath(raw_path)
    if relative.is_absolute() or relative.as_posix() != raw_path or "\\" in raw_path or any(part in ("", ".", "..") for part in relative.parts):
        return "evidence_artifact_invalid"
    root = source_root.resolve()
    try:
        resolved = (root / Path(*relative.parts)).resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            return "evidence_artifact_missing"
        if resolved.stat().st_size > MAX_EVIDENCE_ARTIFACT_BYTES:
            return "evidence_artifact_too_large"
        with resolved.open("rb") as handle:
            content = handle.read(MAX_EVIDENCE_ARTIFACT_BYTES + 1)
        if len(content) > MAX_EVIDENCE_ARTIFACT_BYTES:
            return "evidence_artifact_too_large"
    except (OSError, RuntimeError, ValueError):
        return "evidence_artifact_missing"
    actual_digest = hashlib.sha256(content).hexdigest()
    if actual_digest != digest:
        return "evidence_artifact_digest_mismatch"
    return None


def _evidence_freshness_errors(evidence: Any, *, assessed_at: Any, scope: list[str]) -> list[str]:
    if not isinstance(evidence, dict):
        return ["evidence_record_invalid"]
    errors: list[str] = []
    assessment_time = parse_datetime(assessed_at)
    observed = parse_datetime(evidence.get("observed_at"))
    now = datetime.now(timezone.utc)
    if assessment_time is None:
        errors.append("evidence_time_invalid")
    elif assessment_time > now + MAX_CLOCK_SKEW:
        errors.append("assessment_time_in_future")
    if observed is None:
        errors.append("evidence_time_invalid")
    else:
        if observed > now + MAX_CLOCK_SKEW:
            errors.append("evidence_time_in_future")
        if assessment_time is not None and observed > assessment_time + MAX_CLOCK_SKEW:
            errors.append("evidence_observed_after_assessment")
    valid_until = evidence.get("valid_until")
    expiry = None
    if valid_until is None:
        errors.append("evidence_validity_bound_missing")
    else:
        expiry = parse_datetime(valid_until)
        if assessment_time is None or expiry is None:
            errors.append("evidence_validity_time_invalid")
        elif expiry < assessment_time:
            errors.append("evidence_expired_at_assessment")
        if expiry is not None and expiry < now:
            errors.append("evidence_expired_now")
    max_age_seconds = evidence.get("max_age_seconds")
    if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or max_age_seconds < 1:
        errors.append("evidence_max_age_invalid")
    elif observed is not None:
        max_age_end = observed + timedelta(seconds=max_age_seconds)
        if assessment_time is not None and assessment_time > max_age_end:
            errors.append("evidence_age_exceeded_at_assessment")
        if expiry is not None and expiry > max_age_end:
            errors.append("evidence_expiry_exceeds_max_age")
    if not isinstance(evidence.get("validity_basis"), str) or not evidence["validity_basis"].strip():
        errors.append("evidence_validity_basis_missing")
    for field in ("source", "method", "result"):
        if not isinstance(evidence.get(field), str) or not evidence[field].strip():
            errors.append(f"evidence_{field}_missing")
    allowed_scopes = scope if isinstance(scope, list) else []
    if not isinstance(evidence.get("scope"), str) or not evidence["scope"].strip() or evidence.get("scope") not in allowed_scopes:
        errors.append("evidence_scope_outside_assessment")
    return errors


def _evidence_errors(evidence: Any, *, assessed_at: Any, scope: list[str], source_root: Path) -> list[str]:
    if not isinstance(evidence, dict):
        return ["evidence_record_invalid"]
    errors = _evidence_freshness_errors(evidence, assessed_at=assessed_at, scope=scope)
    artifact_error = _artifact_error(evidence.get("artifact"), source_root)
    if artifact_error:
        errors.append(artifact_error)
    return errors


def _report_reference_map(rows: list[dict[str, Any]], prefix: str) -> dict[str, str]:
    references: dict[str, str] = {}
    for index, row in enumerate(rows, 1):
        value = row.get("id") if isinstance(row, dict) else None
        if isinstance(value, str):
            references.setdefault(value, f"{prefix}-{index:04d}")
    return references


def evaluate_gate(assessment: Any, *, source_root: Path | None = None) -> dict[str, Any]:
    schema_errors = validate(assessment, ASSESSMENT_SCHEMA)
    if not isinstance(assessment, dict) or assessment.get("schema_id") != "appsec.assessment/v1":
        return result("INCOMPLETE", "Assessment is missing or has an unsupported schema identifier.", errors=[{"code": "unsupported_assessment", "message": "Expected appsec.assessment/v1."}], exit_code=2)
    if schema_errors:
        return result("INCOMPLETE", "Assessment does not satisfy its schema.", errors=schema_errors, exit_code=2)
    findings = assessment.get("findings", [])
    exceptions = assessment.get("exceptions", [])
    check_refs = _report_reference_map(assessment.get("required_checks", []), "CHECK")
    finding_refs = _report_reference_map(findings, "FINDING")
    exception_refs = _report_reference_map(exceptions, "EXCEPTION")
    try:
        gate_policy = json.loads((BASE / "assets/policies/security-gate-policy.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return result("INCOMPLETE", "Security gate policy is unavailable or invalid.", errors=[{"code": "gate_policy_unavailable", "message": "Bundled gate policy could not be loaded."}], exit_code=2)
    source_root = (source_root or BASE / "examples").resolve()
    failures: list[dict[str, Any]] = []
    incompletes: list[dict[str, Any]] = []
    verified: list[str] = []
    blocking_findings: list[dict[str, Any]] = []
    blocker_check_links: dict[str, str] = {}
    baseline = assessment["baseline"]
    registry_version, known_requirements, known_invariants, known_asvs_ids = _known_baseline_ids()
    baseline_errors: list[dict[str, str]] = []
    if registry_version is None:
        baseline_errors.append({"code": "bundled_baseline_unavailable", "message": "The local requirement and invariant registries could not be checked."})
    elif baseline.get("registry_version") != registry_version:
        baseline_errors.append({"code": "baseline_registry_version_mismatch", "message": "The declared baseline registry version does not match the bundled registry."})

    baseline_items: dict[str, dict[str, Any]] = {}
    check_links: dict[str, list[dict[str, Any]]] = {}
    for item in baseline.get("items", []):
        item_id = item["id"]
        if item_id in baseline_items:
            baseline_errors.append({"code": "duplicate_baseline_item", "message": "A baseline item is declared more than once."})
            continue
        baseline_items[item_id] = item
        if item_id.startswith("ASR-") and item_id not in known_requirements:
            baseline_errors.append({"code": "unknown_requirement_id", "message": "A baseline requirement ID is not in the bundled registry."})
        elif item_id.startswith("INV-") and item_id not in known_invariants:
            baseline_errors.append({"code": "unknown_invariant_id", "message": "A baseline invariant ID is not in the bundled registry."})
        elif item_id.startswith("v5.0.0-") and item_id not in known_asvs_ids:
            baseline_errors.append({"code": "unknown_asvs_id", "message": "A baseline ASVS ID is not in the pinned official release index."})
        if item["applicability"] == "not_applicable":
            if item["check_ids"]:
                baseline_errors.append({"code": "not_applicable_has_checks", "message": "A not-applicable baseline item cannot claim verification checks."})
            continue
        if not item["check_ids"]:
            baseline_errors.append({"code": "applicable_item_without_checks", "message": "Every applicable baseline item must link to at least one check."})
        for check_id in item["check_ids"]:
            check_links.setdefault(check_id, []).append(item)

    required_checks = assessment.get("required_checks", [])
    check_map: dict[str, dict[str, Any]] = {}
    for check in required_checks:
        check_id = check["id"]
        if check_id in check_map:
            baseline_errors.append({"code": "duplicate_check_id", "message": "Required check IDs must be unique."})
            continue
        check_map[check_id] = check
        if check_id not in check_links:
            baseline_errors.append({"code": "orphan_check", "message": "Every required check must be linked from an applicable baseline item."})
    for check_id in check_links:
        if check_id not in check_map:
            baseline_errors.append({"code": "missing_linked_check", "message": "An applicable baseline item references a check that is not declared."})
    if baseline_errors:
        incompletes.extend({"id": "BASELINE", "code": error["code"]} for error in baseline_errors)

    for check_id, check in check_map.items():
        linked_items = check_links.get(check_id, [])
        evidence_rows = check.get("evidence", [])
        evidence_errors: list[str] = []
        for evidence in evidence_rows:
            evidence_errors.extend(_evidence_errors(evidence, assessed_at=assessment["assessed_at"], scope=assessment["scope"], source_root=source_root))
        if evidence_errors:
            incompletes.append({"id": safe_identifier(check_id), "code": "required_check_evidence_invalid", "evidence_errors": sorted(set(evidence_errors))})
        evidence_valid = bool(evidence_rows) and not evidence_errors
        status = check.get("status")
        if status == "verified" and evidence_valid:
            verified.append(check_id)
        elif status == "failed" and evidence_valid:
            linked_ids = [item["id"] for item in linked_items]
            failures.append({"id": check_id, "code": "required_check_failed", "baseline_item_ids": linked_ids})
        else:
            incompletes.append({"id": safe_identifier(check_id), "code": f"required_check_{status}"})
    if not assessment.get("evidence_complete"):
        incompletes.append({"id": "ASSESSMENT", "code": "essential_evidence_marked_incomplete"})
    if not required_checks:
        incompletes.append({"id": "ASSESSMENT", "code": "no_required_checks_declared"})
    for failure in failures:
        linked_ids = failure["baseline_item_ids"]
        synthetic_blocker_id = f"__APPSEC_CHECK_BLOCKER_{len(blocker_check_links) + 1}"
        blocker_check_links[synthetic_blocker_id] = failure["id"]
        blocking_findings.append({
            "id": synthetic_blocker_id,
            "classification": "requirement_violation",
            "requirement_ids": [item_id for item_id in linked_ids if item_id.startswith("ASR-")],
            "invariant_ids": [item_id for item_id in linked_ids if item_id.startswith("INV-")],
            "asvs_references": [item_id for item_id in linked_ids if item_id.startswith("v5.0.0-")],
            "severity": "high",
            "verification_state": "verified",
            "evidence": [],
        })

    finding_ids: set[str] = set()
    for finding in findings:
        classification = finding.get("classification")
        raw_finding_id = finding.get("id")
        if raw_finding_id in finding_ids:
            incompletes.append({"id": safe_identifier(raw_finding_id), "code": "duplicate_finding_id"})
            continue
        finding_ids.add(raw_finding_id)
        if classification in ("confirmed_vulnerability", "requirement_violation"):
            finding_id = safe_identifier(finding.get("id"))
            finding_evidence = finding.get("evidence", [])
            finding_errors: list[str] = []
            for evidence in finding_evidence:
                finding_errors.extend(_evidence_errors(evidence, assessed_at=assessment["assessed_at"], scope=assessment["scope"], source_root=source_root))
            if finding.get("verification_state") != "verified" or not finding_evidence or finding_errors:
                incompletes.append({"id": finding_id, "code": "blocking_classification_without_verified_artifact_evidence", "evidence_errors": sorted(set(finding_errors))})
                continue
            severity = finding.get("severity")
            invariants = finding.get("invariant_ids", [])
            condition_codes = set(finding.get("security_condition_codes", []))
            always_block = bool(invariants) or bool(condition_codes.intersection(set(gate_policy.get("always_blocking_conditions", []))))
            if (classification == "requirement_violation" and gate_policy.get("blocking_requirement_violation") is True) or (classification == "confirmed_vulnerability" and severity in gate_policy.get("blocking_confirmed_severities", [])) or always_block:
                blocking_findings.append(finding)

    valid_exceptions: dict[str, list[str]] = {}
    used_exception_ids: set[str] = set()
    schema_valid_exceptions: list[dict[str, Any]] = []
    rejected_exceptions: list[dict[str, Any]] = []
    unmatched_exception_errors: dict[str, list[str]] = {}
    exception_ids: set[str] = set()
    for exc in exceptions:
        if not isinstance(exc, dict):
            rejected_exceptions.append({"id": "invalid-exception", "errors": ["exception is not an object"]})
            continue
        exception_id = exc.get("id")
        if exception_id in exception_ids:
            rejected_exceptions.append({"id": safe_identifier(exception_id), "errors": ["duplicate exception ID"]})
            continue
        exception_ids.add(exception_id)
        schema_errs = validate(exc, EXCEPTION_SCHEMA)
        semantic = _exception_semantics(exc, assessment)
        if schema_errs or semantic:
            rejected_exceptions.append({"id": safe_identifier(exc.get("id")), "errors": [e["code"] for e in schema_errs] + semantic})
            continue
        schema_valid_exceptions.append(exc)
        any_id_match = False
        scope_mismatch = False
        for blocker in blocking_findings:
            matching = (
                blocker.get("id") in exc.get("finding_ids", [])
                or bool(set(blocker.get("requirement_ids", [])).intersection(exc.get("requirement_ids", [])))
                or bool(set(blocker.get("invariant_ids", [])).intersection(exc.get("invariant_ids", [])))
                or bool(set(blocker.get("asvs_references", [])).intersection(exc.get("requirement_ids", [])))
            )
            if not matching:
                continue
            any_id_match = True
            if blocker.get("id") in blocker_check_links:
                related_check_id = blocker_check_links[blocker["id"]]
                blocker_scopes = [row.get("scope") for row in check_map.get(related_check_id, {}).get("evidence", [])]
            else:
                matching_finding = next((row for row in findings if row.get("id") == blocker.get("id")), {})
                blocker_scopes = [row.get("scope") for row in matching_finding.get("evidence", [])]
            if exc.get("scope") not in blocker_scopes:
                scope_mismatch = True
                continue
            valid_exceptions.setdefault(str(blocker.get("id")), []).append(str(exc.get("id")))
            used_exception_ids.add(str(exc.get("id")))
        if any_id_match and scope_mismatch and str(exc.get("id")) not in used_exception_ids:
            unmatched_exception_errors[str(exc.get("id"))] = ["exception scope does not match the affected finding or check evidence scope"]
    for exc in schema_valid_exceptions:
        if str(exc.get("id")) not in used_exception_ids:
            errors = unmatched_exception_errors.get(str(exc.get("id")), ["exception does not match an active blocking finding or failed baseline check"])
            rejected_exceptions.append({"id": safe_identifier(exc.get("id")), "errors": errors})
    unexcepted = [f for f in blocking_findings if not valid_exceptions.get(str(f.get("id")))]
    if unexcepted:
        status = "FAIL"
    elif rejected_exceptions:
        status = "INCOMPLETE"
    elif incompletes:
        status = "INCOMPLETE"
    elif blocking_findings:
        status = "EXCEPTION"
    else:
        status = "PASS"
    blocker_summaries = [{"id": safe_identifier(f.get("id")), "classification": f.get("classification"), "severity": f.get("severity"), "requirement_ids": f.get("requirement_ids", []), "invariant_ids": f.get("invariant_ids", []), "exception_ids": valid_exceptions.get(str(f.get("id")), [])} for f in blocking_findings]
    def report_ref(value: Any) -> str:
        if value in blocker_check_links:
            return check_refs.get(blocker_check_links[value], "REDACTED-REFERENCE")
        if value in finding_refs:
            return finding_refs[value]
        if value in check_refs:
            return check_refs[value]
        if value in exception_refs:
            return exception_refs[value]
        if value in ("BASELINE", "ASSESSMENT"):
            return value
        return "REDACTED-REFERENCE"

    reported_incompletes = [{**row, "id": report_ref(row.get("id"))} for row in incompletes]
    reported_failures = [{**row, "id": report_ref(row.get("id"))} for row in failures]
    reported_blockers = [{"id": report_ref(f.get("id")), "classification": f.get("classification"), "severity": f.get("severity"), "requirement_ids": f.get("requirement_ids", []), "invariant_ids": f.get("invariant_ids", []), "asvs_references": f.get("asvs_references", []), "exception_refs": [exception_refs.get(value, "REDACTED-REFERENCE") for value in valid_exceptions.get(str(f.get("id")), [])]} for f in blocking_findings]
    reported_rejections = [{"id": report_ref(row.get("id")), "errors": row.get("errors", [])} for row in rejected_exceptions]
    reported_checks = [{"ref": check_refs.get(row.get("id"), "REDACTED-REFERENCE"), "input_index": index, "status": row.get("status")} for index, row in enumerate(required_checks)]
    return result(status, {"PASS": "Every explicitly selected applicable baseline item links to a check with structured evidence inside its declared validity period, and no blocking verified issue was found.", "FAIL": "At least one verified blocking issue or failed required check remains unexcepted.", "INCOMPLETE": "Baseline, evidence, scope, applicability, verification, or exception data is insufficient for approval.", "EXCEPTION": "Blocking risks remain visible under current formal exceptions; this is risk acceptance, not a verified control."}[status], baseline_item_ids=sorted(baseline_items), check_refs=reported_checks, verified_check_refs=[check_refs.get(value, "REDACTED-REFERENCE") for value in verified], incomplete_checks=reported_incompletes, baseline_errors=baseline_errors, failed_checks=reported_failures, blocking_findings=reported_blockers, rejected_exceptions=reported_rejections, exit_code={"PASS": 0, "FAIL": 1, "INCOMPLETE": 2, "EXCEPTION": 3}[status], limitations=["Report references are positional and intentionally omit user-provided assessment, target, check, finding and exception identifiers to avoid echoing token-like values.", "PASS covers only the explicitly selected baseline items. The tool cannot determine whether the selection denominator includes every applicable requirement.", "The gate checks local evidence-artifact presence, SHA-256 match, declared scope and validity interval; it does not authenticate the producer, independently reproduce the test, interpret artifact contents, or prove that the declared target revision is the analyzed deployment.", "Validity intervals are selected per evidence record; no universal maximum age is imposed. Reviewers must justify each interval against control volatility, threat changes and assessment scope.", "Approver authority, compensating-control effectiveness, business context and deployment facts require human or external verification.", "An EXCEPTION status is not technical approval and does not convert a finding or requirement into a verified control."])


def compare_assessments(before: Any, after: Any) -> dict[str, Any]:
    if validate(before, ASSESSMENT_SCHEMA) or validate(after, ASSESSMENT_SCHEMA):
        return result("INCOMPLETE", "Both audit inputs must be valid appsec.assessment/v1 objects.", errors=[{"code": "assessment_invalid", "message": "At least one assessment failed schema validation."}], changes={})
    if before.get("target") != after.get("target"):
        return result("INCOMPLETE", "Audit targets differ; findings cannot be compared as a like-for-like assessment.", errors=[{"code": "target_mismatch", "message": "Targets must match."}], changes={})
    old = {f.get("id"): f for f in before.get("findings", [])}
    new = {f.get("id"): f for f in after.get("findings", [])}
    added = sorted(set(new) - set(old))
    resolved = sorted(set(old) - set(new))
    changed = []
    for finding_id in sorted(set(old).intersection(new)):
        fields = ("classification", "severity", "confidence", "verification_state", "fix_state", "requirement_ids", "invariant_ids")
        diff = {field: {"before": old[finding_id].get(field), "after": new[finding_id].get(field)} for field in fields if old[finding_id].get(field) != new[finding_id].get(field)}
        if diff:
            changed.append({"id": safe_identifier(finding_id), "changed_fields": diff})
    check_map = lambda assessment: {row.get("id"): row.get("status") for row in assessment.get("required_checks", [])}
    old_checks, new_checks = check_map(before), check_map(after)
    check_changes = [{"id": safe_identifier(check_id), "before": old_checks.get(check_id), "after": new_checks.get(check_id)} for check_id in sorted(set(old_checks) | set(new_checks)) if old_checks.get(check_id) != new_checks.get(check_id)]
    return result("PASS", "Assessments were compared by stable finding and requirement identifiers; removed findings are not independently proven fixed.", target=safe_identifier(after.get("target")), before_assessment_id=safe_identifier(before.get("assessment_id")), after_assessment_id=safe_identifier(after.get("assessment_id")), changes={"added_finding_ids": [safe_identifier(v) for v in added], "removed_finding_ids": [safe_identifier(v) for v in resolved], "changed_findings": changed, "required_check_changes": check_changes}, limitations=["A finding missing from the new assessment may have been omitted rather than fixed; verify its regression evidence.", "Evidence quality and assessment-scope equivalence are not proven by identifier comparison."])


def assess_residual_risks(model: Any) -> dict[str, Any]:
    if not isinstance(model, dict) or model.get("schema_id") != "appsec.threat-model/v1":
        return result("INCOMPLETE", "Residual-risk input is not a supported threat model.", errors=[{"code": "unsupported_threat_model", "message": "Expected appsec.threat-model/v1."}], risks=[])
    rows = model.get("residual_risks", [])
    gaps = []
    reviewed = []
    today = date.today()
    for index, risk in enumerate(rows if isinstance(rows, list) else []):
        if not isinstance(risk, dict):
            continue
        due = parse_date(risk.get("review_date"))
        status = "review_current" if due and due >= today else "review_overdue" if due else "review_date_invalid_or_missing"
        if status != "review_current":
            gaps.append({"risk_id": safe_identifier(risk.get("id")), "code": status})
        reviewed.append({"risk_id": safe_identifier(risk.get("id")), "status": status, "review_date": due.isoformat() if due else None, "affected_asset_count": len(risk.get("affected_asset_ids", [])) if isinstance(risk.get("affected_asset_ids"), list) else None})
    if not rows:
        gaps.append({"risk_id": "none-declared", "code": "no_residual_risks_declared", "message": "Absence of declared residual risks is not proof that none exist."})
    return result("INCOMPLETE" if gaps else "PASS", "Residual-risk register dates and explicit ownership records were checked; risk acceptability was not scored.", risks=reviewed, gaps=gaps, limitations=["No generic numeric risk score or prioritization formula is applied.", "Threat discovery, impact estimates, owners, compensating controls, appetite and legal obligations need context-specific review."])
