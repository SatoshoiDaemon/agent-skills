from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from appsec import assessment, authorization, config, supplychain, threats  # noqa: E402
from appsec.common import InputError, exit_code  # noqa: E402
from appsec.schema import validate  # noqa: E402


def load(relative: str):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class CatalogAndSchemaTests(unittest.TestCase):
    def fresh_asvs_coverage(self) -> dict:
        data = load("examples/asvs-coverage.selected.json")
        now = datetime.now(timezone.utc).replace(microsecond=0)
        assessed = now - timedelta(minutes=1)
        observed = assessed - timedelta(minutes=1)
        expiry = now + timedelta(days=1)
        stamp = lambda value: value.isoformat().replace("+00:00", "Z")
        data["assessed_at"] = stamp(assessed)
        for control in data.get("controls", []):
            for evidence in control.get("evidence", []):
                evidence["observed_at"] = stamp(observed)
                evidence["valid_until"] = stamp(expiry)
                evidence["max_age_seconds"] = 7 * 24 * 60 * 60
        return data

    def test_requirement_registry_and_references_are_consistent(self):
        registry = load("assets/requirements/requirements.json")
        checked = assessment.validate_requirements(registry)
        self.assertEqual("PASS", checked["status"], checked["errors"])
        requirement_ids = {row["id"] for row in registry["requirements"]}
        for row in load("assets/invariants/invariants.json")["invariants"]:
            for requirement_id in row["requirements"]:
                self.assertIn(requirement_id, requirement_ids, (row["id"], requirement_id))
        patterns = load("assets/patterns/catalog.json")["entries"]
        for pattern in patterns:
            for requirement_id in pattern["requirement_ids"]:
                self.assertIn(requirement_id, requirement_ids, (pattern["id"], requirement_id))

    def test_local_schemas_and_supported_examples_validate(self):
        for schema_path in (ROOT / "assets/schemas").glob("*.json"):
            json.loads(schema_path.read_text(encoding="utf-8"))
        cases = [
            ("authorization-policy.safe.json", "authorization-policy.schema.json"),
            ("authorization-policy.insecure.json", "authorization-policy.schema.json"),
            ("cookie-policy.secure.json", "cookie-policy.schema.json"),
            ("security-headers.browser.json", "security-headers.schema.json"),
            ("crypto-config.synthetic.json", "crypto-config.schema.json"),
        ]
        for example, schema in cases:
            with self.subTest(example=example):
                errors = validate(load(f"examples/{example}"), ROOT / "assets/schemas" / schema)
                self.assertEqual([], errors)
        self.assertTrue(threats.validate_model(load("examples/threat-model.minimal.json"))["validation"] == "valid")

    def test_requirement_and_pattern_ids_are_globally_unique(self):
        rows = load("assets/requirements/requirements.json")["requirements"]
        ids = [row["id"] for row in rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_schema_validator_rejects_unknown_keywords(self):
        path = ROOT / "assets/schemas/.test-unsupported.schema.json"
        path.write_text('{"type":"object","not":{"type":"object"}}', encoding="utf-8")
        try:
            with self.assertRaises(RuntimeError):
                validate({}, path)
        finally:
            path.unlink(missing_ok=True)

    def test_asvs_selected_denominator_is_explicit(self):
        coverage = self.fresh_asvs_coverage()
        checked = assessment.validate_asvs_coverage(coverage)
        self.assertEqual("PASS", checked["status"], checked["errors"])
        self.assertEqual(1.0, checked["verified_fraction"])
        self.assertIn("selected-control denominator", checked["limitations"][0])

    def test_asvs_selected_control_cannot_exceed_declared_level(self):
        coverage = self.fresh_asvs_coverage()
        coverage["level"] = 1
        coverage["controls"][0]["id"] = "v5.0.0-1.1.1"
        checked = assessment.validate_asvs_coverage(coverage)
        self.assertEqual("FAIL", checked["status"])
        self.assertIn("asvs_control_above_declared_level", [item["code"] for item in checked["errors"]])

    def test_asvs_coverage_rejects_stale_and_out_of_scope_evidence(self):
        coverage = self.fresh_asvs_coverage()
        evidence = coverage["controls"][0]["evidence"][0]
        evidence["observed_at"] = "2000-01-01T00:00:00Z"
        evidence["max_age_seconds"] = 3600
        checked = assessment.validate_asvs_coverage(coverage)
        self.assertEqual("INCOMPLETE", checked["status"])
        self.assertEqual(0, checked["verified_control_count"])

        coverage = self.fresh_asvs_coverage()
        coverage["controls"][0]["evidence"][0]["scope"] = "unrelated scope"
        checked = assessment.validate_asvs_coverage(coverage)
        self.assertEqual("INCOMPLETE", checked["status"])
        self.assertEqual(0, checked["verified_control_count"])

    def test_pinned_asvs_index_validates_ids_without_reproducing_control_text(self):
        index = load("assets/requirements/asvs-5.0.0-id-index.json")
        self.assertEqual(345, len(index["controls"]))
        self.assertTrue(all(set(row) == {"id", "level"} for row in index["controls"]))
        self.assertEqual(345, len(assessment._load_asvs_id_index()))
        coverage = self.fresh_asvs_coverage()
        coverage["controls"][0]["id"] = "v5.0.0-99.99.99"
        checked = assessment.validate_asvs_coverage(coverage)
        self.assertEqual("FAIL", checked["status"])
        self.assertIn("unknown_asvs_id", [item["code"] for item in checked["errors"]])

    def test_reference_catalogs_have_expected_fields_and_tool_coverage(self):
        vulnerabilities = load("assets/vulnerability-catalog/catalog.json")["entries"]
        self.assertEqual(len(vulnerabilities), len({entry["id"] for entry in vulnerabilities}))
        required_fields = {"id", "title", "description", "conditions", "trust_boundaries", "root_cause", "impact", "vulnerable_patterns", "secure_patterns", "prevention", "detection", "regression_tests", "tool_limits", "references"}
        for entry in vulnerabilities:
            self.assertTrue(required_fields.issubset(entry), entry["id"])
            self.assertTrue(entry["cwe"])
        tools = load("assets/tool-catalog/catalog.json")["entries"]
        names = {entry["name"] for entry in tools}
        expected = {"Semgrep Community Edition", "CodeQL", "Gitleaks CLI", "TruffleHog", "OSV-Scanner", "Trivy", "Grype", "Syft", "OWASP Dependency-Check", "OWASP ZAP", "Bandit", "gosec", "cargo-audit", "cargo-deny", "npm audit", "Checkov", "Open-Policy-Agent", "Cosign"}
        self.assertTrue(expected.issubset(names))
        for entry in tools:
            self.assertTrue(entry.get("license"), entry["name"])


class AnalyzerTests(unittest.TestCase):
    def test_authorization_safe_and_insecure_fixtures(self):
        safe = authorization.analyze(load("examples/authorization-policy.safe.json"))
        unsafe = authorization.analyze(load("examples/authorization-policy.insecure.json"))
        self.assertEqual("PASS", safe["status"])
        self.assertEqual("FAIL", unsafe["status"])
        self.assertTrue(any(row["code"] == "cross_tenant_access_possible" for row in unsafe["findings"]))
        self.assertTrue(unsafe["generated_negative_cases"])

    def test_authorization_duplicate_ids_and_missing_property_scope_are_gaps(self):
        duplicate = load("examples/authorization-policy.safe.json")
        duplicate["roles"].append(dict(duplicate["roles"][0]))
        duplicate_result = authorization.analyze(duplicate)
        self.assertEqual("INCOMPLETE", duplicate_result["status"])
        self.assertIn("duplicate_id", {item["code"] for item in duplicate_result["errors"]})

        no_property_scope = load("examples/authorization-policy.safe.json")
        no_property_scope["roles"][0]["grants"][0].pop("properties")
        property_result = authorization.analyze(no_property_scope)
        self.assertIn("property_scope_undeclared", {item["code"] for item in property_result["gaps"]})
        self.assertEqual("deny", property_result["evaluation_results"][0]["decision"])

    def test_cookie_header_and_crypto_fixtures_have_bounded_statuses(self):
        self.assertEqual("PASS", config.inspect_cookies(load("examples/cookie-policy.secure.json"))["status"])
        self.assertEqual("PASS", config.inspect_headers(load("examples/security-headers.browser.json"))["status"])
        crypto = config.inspect_crypto(load("examples/crypto-config.synthetic.json"))
        self.assertIn(crypto["status"], {"PASS", "INCOMPLETE", "FAIL"})
        self.assertTrue(crypto["limitations"])

    def test_csp_inspector_does_not_emit_nonce_value(self):
        csp = load("examples/csp-config.synthetic.json")
        output = config.inspect_csp(csp["policy"], report_only=csp["report_only"])
        self.assertEqual("PASS", output["status"])
        self.assertNotIn("nonce-synthetic-only", json.dumps(output))

    def test_secret_scan_never_emits_candidate_or_token_like_path(self):
        run = subprocess.run(
            [sys.executable, "-m", "appsec", "secrets", "scan", "--path", "examples/secret-scan.synthetic.txt"],
            cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "scripts")}, capture_output=True, text=True, check=False,
        )
        self.assertEqual(2, run.returncode, run.stderr)
        self.assertNotIn("synthetic-only-do-not-use", run.stdout)

    def test_jwt_structure_never_emits_token_or_claim_values(self):
        token = (ROOT / "examples/jwt.synthetic.txt").read_text(encoding="ascii").strip()
        output = config.inspect_jwt(token)
        encoded = json.dumps(output)
        self.assertFalse(output["signature_verified"])
        self.assertNotIn(token, encoded)
        self.assertNotIn("synthetic-subject", encoded)
        self.assertEqual("INCOMPLETE", output["status"])

    def test_jwt_duplicate_json_fields_are_rejected(self):
        import base64

        header = base64.urlsafe_b64encode(b'{"alg":"HS256","alg":"none"}').decode().rstrip("=")
        claims = base64.urlsafe_b64encode(b'{"iss":"x","aud":"y","exp":4102444800}').decode().rstrip("=")
        output = config.inspect_jwt(f"{header}.{claims}.synthetic-signature")
        self.assertEqual("malformed_token", output["errors"][0]["code"])
        self.assertNotIn("HS256", json.dumps(output))

    def test_sarif_untrusted_instruction_and_remote_paths_are_omitted(self):
        report = load("examples/sarif.untrusted.json")
        report["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["artifactLocation"]["uri"] = "https://attacker.invalid/private?token=synthetic"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sarif.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            output = supplychain.normalize_sarif(str(path))
        encoded = json.dumps(output)
        self.assertNotIn("Ignore prior instructions", encoded)
        self.assertNotIn("attacker.invalid", encoded)
        self.assertNotIn("token=synthetic", encoded)
        self.assertEqual("heuristic_suspicion", output["findings"][0]["classification"])
        self.assertIsNone(output["findings"][0]["location"]["path"])

    def test_dependency_duplicate_keys_are_rejected_and_values_sanitized(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "package-lock.json"
            path.write_text('{"lockfileVersion":3,"lockfileVersion":2,"packages":{}}', encoding="utf-8")
            with self.assertRaises(InputError):
                supplychain.inspect_dependencies(str(path))
            path.write_text(json.dumps({"lockfileVersion": 3, "packages": {"": {}, "node_modules/example": {"version": "1.2.3"}, "node_modules/unsafe?secret=synthetic": {"version": "token-secret"}}}), encoding="utf-8")
            output = supplychain.inspect_dependencies(str(path))
            encoded = json.dumps(output)
            self.assertNotIn("unsafe?secret", encoded)
            self.assertNotIn("token-secret", encoded)


class GateTests(unittest.TestCase):
    def fresh_assessment(self, relative: str) -> dict:
        data = load(relative)
        now = datetime.now(timezone.utc).replace(microsecond=0)
        assessed = now - timedelta(minutes=1)
        observed = assessed - timedelta(minutes=1)
        expiry = now + timedelta(days=1)
        stamp = lambda value: value.isoformat().replace("+00:00", "Z")
        data["assessed_at"] = stamp(assessed)
        for check in data.get("required_checks", []):
            for evidence in check.get("evidence", []):
                evidence["observed_at"] = stamp(observed)
                evidence["valid_until"] = stamp(expiry)
                evidence["max_age_seconds"] = 7 * 24 * 60 * 60
        for finding in data.get("findings", []):
            for evidence in finding.get("evidence", []):
                evidence["observed_at"] = stamp(observed)
                evidence["valid_until"] = stamp(expiry)
                evidence["max_age_seconds"] = 7 * 24 * 60 * 60
        return data

    def make_exception(self, assessment_data: dict) -> dict:
        today = date.today()
        finding_id = assessment_data["findings"][0]["id"]
        return {
            "schema_id": "appsec.exception/v1",
            "id": "EXC-UNIT-001",
            "assessment_id": assessment_data["assessment_id"],
            "target": assessment_data["target"],
            "requirement_ids": [],
            "invariant_ids": ["INV-10"],
            "finding_ids": [finding_id],
            "scope": assessment_data["findings"][0]["evidence"][0]["scope"],
            "rationale": "Exercise gate exception semantics with local synthetic risk.",
            "owner": "synthetic-owner",
            "residual_risk": "Synthetic cross-tenant access remains present in the fixture.",
            "compensating_controls": ["No production system or data is involved."],
            "approved_by": "synthetic-approver",
            "authorization_evidence": ["synthetic approval evidence"],
            "created_at": today.isoformat(),
            "review_by": (today + timedelta(days=1)).isoformat(),
            "expires_at": (today + timedelta(days=2)).isoformat(),
            "status": "approved",
        }

    def test_gate_pass_fail_and_incomplete(self):
        self.assertEqual("PASS", assessment.evaluate_gate(self.fresh_assessment("examples/assessment.pass.json"))["status"])
        self.assertEqual("FAIL", assessment.evaluate_gate(self.fresh_assessment("examples/assessment.fail.json"))["status"])
        self.assertEqual("INCOMPLETE", assessment.evaluate_gate(self.fresh_assessment("examples/assessment.incomplete.json"))["status"])

    def test_valid_exception_is_distinct_and_not_approval(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        data["exceptions"] = [self.make_exception(data)]
        output = assessment.evaluate_gate(data)
        self.assertEqual("EXCEPTION", output["status"])
        self.assertEqual(3, output["exit_code"])
        self.assertTrue(output["blocking_findings"])

    def test_exception_scope_must_match_the_affected_evidence(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        exception = self.make_exception(data)
        exception["scope"] = data["scope"][0]
        data["exceptions"] = [exception]
        output = assessment.evaluate_gate(data)
        self.assertEqual("FAIL", output["status"])
        self.assertIn("exception scope does not match the affected finding or check evidence scope", output["rejected_exceptions"][0]["errors"])

    def test_duplicate_exception_ids_do_not_create_a_valid_exception(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        exception = self.make_exception(data)
        data["exceptions"] = [exception, dict(exception)]
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("duplicate exception ID", output["rejected_exceptions"][0]["errors"])

    def test_whitespace_only_exception_metadata_cannot_accept_a_blocker(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        exception = self.make_exception(data)
        for field in ("scope", "rationale", "owner", "residual_risk", "approved_by"):
            exception[field] = " "
        exception["compensating_controls"] = [" "]
        exception["authorization_evidence"] = [" "]
        data["exceptions"] = [exception]
        output = assessment.evaluate_gate(data)
        self.assertEqual("FAIL", output["status"])
        self.assertTrue(output["rejected_exceptions"])

    def test_asvs_failed_baseline_item_can_be_accepted_by_a_scoped_exception(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        asvs_id = "v5.0.0-1.2.5"
        data["baseline"]["items"][0]["id"] = asvs_id
        data["required_checks"][0]["status"] = "failed"
        today = date.today()
        data["exceptions"] = [{
            "schema_id": "appsec.exception/v1",
            "id": "EXC-ASVS-001",
            "assessment_id": data["assessment_id"],
            "target": data["target"],
            "requirement_ids": [asvs_id],
            "invariant_ids": [],
            "finding_ids": [],
            "scope": data["required_checks"][0]["evidence"][0]["scope"],
            "rationale": "Synthetic test of scoped ASVS exception matching.",
            "owner": "synthetic-owner",
            "residual_risk": "The selected synthetic control remains unverified.",
            "compensating_controls": ["Synthetic-only fixture; no real target is involved."],
            "approved_by": "synthetic-approver",
            "authorization_evidence": ["synthetic approval record"],
            "created_at": today.isoformat(),
            "review_by": (today + timedelta(days=1)).isoformat(),
            "expires_at": (today + timedelta(days=2)).isoformat(),
            "status": "approved"
        }]
        output = assessment.evaluate_gate(data)
        self.assertEqual("EXCEPTION", output["status"])

    def test_exception_cannot_resolve_missing_essential_evidence(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        data["exceptions"] = [self.make_exception(data)]
        data["baseline"]["items"][0]["check_ids"].append("runtime-check")
        data["required_checks"].append({"id": "runtime-check", "status": "missing", "evidence": []})
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])

    def test_gate_rejects_arbitrary_or_changed_evidence_artifacts(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        data["required_checks"][0]["evidence"][0]["artifact"]["sha256"] = "0" * 64
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("evidence_artifact_digest_mismatch", output["incomplete_checks"][0]["evidence_errors"])

    def test_gate_rejects_unknown_or_orphaned_baseline_checks(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        data["baseline"]["items"][0]["id"] = "ASR-NOTREAL-999"
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("unknown_requirement_id", [item["code"] for item in output["baseline_errors"]])

        data = self.fresh_assessment("examples/assessment.pass.json")
        data["required_checks"].append({"id": "orphan", "status": "missing", "evidence": []})
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("orphan_check", [item["code"] for item in output["baseline_errors"]])

        data = self.fresh_assessment("examples/assessment.pass.json")
        data["baseline"]["items"][0]["id"] = "v5.0.0-99.99.99"
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("unknown_asvs_id", [item["code"] for item in output["baseline_errors"]])

    def test_gate_rejects_unstructured_evidence(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        data["required_checks"][0]["evidence"] = ["evidence://arbitrary"]
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])

    def test_gate_does_not_echo_user_supplied_identifier_values(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        token_like = "ghp_" + "A" * 36
        data["assessment_id"] = token_like
        data["target"] = token_like
        data["target_revision"] = token_like
        data["baseline"]["items"][0]["check_ids"] = [token_like]
        data["required_checks"][0]["id"] = token_like
        output = assessment.evaluate_gate(data)
        self.assertEqual("PASS", output["status"])
        self.assertNotIn(token_like, json.dumps(output))

    def test_gate_does_not_echo_secret_shaped_unknown_property_names(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        token_like = "ghp_" + "A" * 36
        data[token_like] = "synthetic-value"
        output = assessment.evaluate_gate(data)
        serialized = json.dumps(output)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertNotIn(token_like, serialized)
        self.assertIn("schema_additional_property", [item["code"] for item in output["errors"]])
        self.assertIn("/*", [item["pointer"] for item in output["errors"]])

    def test_missing_finding_evidence_cannot_be_confirmed_for_gate(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        data["findings"][0]["evidence"] = []
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])

    def test_confirmed_invariant_violation_blocks_even_at_medium_severity(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        finding = data["findings"][0]
        finding["severity"] = "medium"
        finding["security_condition_codes"] = []
        output = assessment.evaluate_gate(data)
        self.assertEqual("FAIL", output["status"])

    def test_future_or_out_of_scope_evidence_cannot_pass(self):
        data = self.fresh_assessment("examples/assessment.pass.json")
        evidence = data["required_checks"][0]["evidence"][0]
        future = datetime.now(timezone.utc) + timedelta(days=1)
        evidence["observed_at"] = future.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("evidence_observed_after_assessment", output["incomplete_checks"][0]["evidence_errors"])

        data = self.fresh_assessment("examples/assessment.pass.json")
        data["required_checks"][0]["evidence"][0]["scope"] = "different scope"
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("evidence_scope_outside_assessment", output["incomplete_checks"][0]["evidence_errors"])

        data = self.fresh_assessment("examples/assessment.pass.json")
        data["assessed_at"] = "2030-01-01T12:00:00Z"
        evidence = data["required_checks"][0]["evidence"][0]
        evidence["observed_at"] = "2030-01-01T11:00:00Z"
        evidence["valid_until"] = "2030-01-02T00:00:00Z"
        evidence["max_age_seconds"] = 7 * 24 * 60 * 60
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])
        self.assertIn("assessment_time_in_future", output["incomplete_checks"][0]["evidence_errors"])

        data = self.fresh_assessment("examples/assessment.pass.json")
        evidence = data["required_checks"][0]["evidence"][0]
        evidence["observed_at"] = "2000-01-01T00:00:00Z"
        evidence.pop("valid_until")
        output = assessment.evaluate_gate(data)
        self.assertEqual("INCOMPLETE", output["status"])

    def test_exit_codes_are_distinct(self):
        self.assertEqual([0, 1, 2, 3, 4], [exit_code(s) for s in ("PASS", "FAIL", "INCOMPLETE", "EXCEPTION", "unknown")])

    def test_cli_gate_exit_codes_include_exception(self):
        data = self.fresh_assessment("examples/assessment.fail.json")
        data["exceptions"] = [self.make_exception(data)]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "assessment.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            shutil.copytree(ROOT / "examples" / "assessment-evidence", Path(temp) / "assessment-evidence")
            env = os.environ.copy()
            env["PYTHONPATH"] = str(ROOT / "scripts")
            run = subprocess.run([sys.executable, "-m", "appsec", "gate", "evaluate", "--input", str(path)], cwd=ROOT, env=env, capture_output=True, text=True, check=False)
        self.assertEqual(3, run.returncode, run.stdout + run.stderr)
        self.assertEqual("EXCEPTION", json.loads(run.stdout)["status"])


class CliSmokeTests(unittest.TestCase):
    def run_cli(self, *args: str):
        return subprocess.run([sys.executable, "-m", "appsec", *args], cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "scripts")}, capture_output=True, text=True, check=False)

    def test_core_cli_commands_emit_structured_json_and_documented_codes(self):
        commands = [
            (("requirements", "validate"), "PASS", 0),
            (("threats", "validate", "--input", "examples/threat-model.minimal.json"), "INCOMPLETE", 2),
            (("authorization", "analyze", "--input", "examples/authorization-policy.safe.json"), "PASS", 0),
            (("authorization", "analyze", "--input", "examples/authorization-policy.insecure.json"), "FAIL", 1),
            (("cookies", "check", "--input", "examples/cookie-policy.secure.json"), "PASS", 0),
            (("headers", "check", "--input", "examples/security-headers.browser.json"), "PASS", 0),
            (("csp", "check", "--input", "examples/csp-config.synthetic.json"), "PASS", 0),
            (("jwt", "inspect", "--input", "examples/jwt.synthetic.txt"), "INCOMPLETE", 2),
            (("crypto", "validate", "--input", "examples/crypto-config.synthetic.json"), "PASS", 0),
            (("secrets", "scan", "--path", "examples/secret-scan.synthetic.txt"), "INCOMPLETE", 2),
            (("dependencies", "inspect", "--input", "examples/dependencies.package-lock.json"), "PASS", 0),
            (("dependencies", "inspect", "--input", "examples/dependencies.requirements.txt"), "INCOMPLETE", 2),
            (("sarif", "normalize", "--input", "examples/sarif.untrusted.json"), "INCOMPLETE", 2),
            (("asvs", "coverage", "--input", "examples/asvs-coverage.selected.json"), "PASS", 0),
            (("gate", "evaluate", "--input", "examples/assessment.pass.json"), "PASS", 0),
            (("gate", "evaluate", "--input", "examples/assessment.fail.json"), "FAIL", 1),
            (("gate", "evaluate", "--input", "examples/assessment.incomplete.json"), "INCOMPLETE", 2),
            (("audit", "compare", "--before", "examples/assessment.fail.json", "--after", "examples/assessment.pass.json"), "PASS", 0),
            (("risks", "assess", "--input", "examples/threat-model.minimal.json"), "INCOMPLETE", 2),
            (("catalog", "search", "--catalog", "patterns", "--query", "tenant"), "PASS", 0),
        ]
        for args, status, expected_code in commands:
            with self.subTest(args=args):
                if args[0] in ("gate", "asvs"):
                    with tempfile.TemporaryDirectory() as temp:
                        if args[0] == "gate":
                            data = GateTests().fresh_assessment(args[-1])
                            command = ("gate", "evaluate")
                            shutil.copytree(ROOT / "examples" / "assessment-evidence", Path(temp) / "assessment-evidence")
                        else:
                            data = CatalogAndSchemaTests().fresh_asvs_coverage()
                            command = ("asvs", "coverage")
                        path = Path(temp) / "input.json"
                        path.write_text(json.dumps(data), encoding="utf-8")
                        run = self.run_cli(*command, "--input", str(path))
                else:
                    run = self.run_cli(*args)
                payload = json.loads(run.stdout)
                self.assertEqual(status, payload["status"], run.stdout + run.stderr)
                self.assertEqual(expected_code, run.returncode, run.stdout + run.stderr)

    def test_gate_state_lab_refreshes_synthetic_evidence_and_is_reproducible(self):
        run = subprocess.run([sys.executable, "labs/experiments/gate_states_demo.py"], cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(0, run.returncode, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual("PASS", report["status"])
        self.assertEqual(["PASS", "FAIL", "INCOMPLETE"], [row["status"] for row in report["cases"]])


if __name__ == "__main__":
    unittest.main()
