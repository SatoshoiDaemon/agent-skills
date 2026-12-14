from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/appsec/threats.py"
sys.path.insert(0, str(ROOT / "scripts"))

from appsec import threats


def fixture() -> dict:
    return json.loads((ROOT / "examples/threat-model.minimal.json").read_text(encoding="utf-8"))


class ThreatModelValidationTests(unittest.TestCase):
    def test_fixture_is_structurally_valid_but_explicitly_incomplete(self) -> None:
        result = threats.validate_model(fixture())
        self.assertEqual(result["validation"], "valid")
        self.assertEqual(result["schema_id"], "appsec.threat-model/v1")
        self.assertEqual(result["completeness"], "incomplete")
        self.assertIn("assumption_unresolved", {gap["code"] for gap in result["coverage_gaps"]})
        self.assertIn("completeness_not_proven", {warning["code"] for warning in result["warnings"]})

    def test_declared_complete_coverage_still_is_not_proven(self) -> None:
        model = fixture()
        model["assumptions"][0]["status"] = "validated"
        result = threats.validate_model(model)
        self.assertEqual(result["validation"], "valid")
        self.assertEqual(result["completeness"], "declared_complete_unverified")
        self.assertIn("completeness_not_proven", {warning["code"] for warning in result["warnings"]})

    def test_cross_zone_flow_requires_a_matching_boundary(self) -> None:
        model = fixture()
        model["flows"][0]["trust_boundary_ids"] = []
        result = threats.validate_model(model)
        codes = {error["code"] for error in result["errors"]}
        self.assertEqual(result["validation"], "invalid")
        self.assertIn("flow_missing_boundary", codes)

    def test_flow_cannot_claim_unrelated_boundary(self) -> None:
        model = fixture()
        model["flows"][0]["trust_boundary_ids"] = ["BOUNDARY-API-DB"]
        result = threats.validate_model(model)
        self.assertIn("flow_boundary_mismatch", {error["code"] for error in result["errors"]})

    def test_tenant_partition_boundary_is_explicit_within_a_shared_zone(self) -> None:
        model = fixture()
        flow = model["flows"][0]
        flow["source_component_id"] = "API"
        flow["target_component_id"] = "API"
        flow["tenant_scope"] = "same_tenant"
        flow["trust_boundary_ids"] = ["BOUNDARY-TENANT-ROWS"]
        result = threats.validate_model(model)
        codes = {error["code"] for error in result["errors"]}
        self.assertNotIn("boundary_same_zone", codes)
        self.assertNotIn("flow_boundary_without_zone_change", codes)
        self.assertNotIn("tenant_boundary_missing", codes)

    def test_cross_tenant_flow_requires_tenant_partition_enforcement(self) -> None:
        model = fixture()
        model["flows"][0]["tenant_scope"] = "cross_tenant"
        model["flows"][0]["trust_boundary_ids"] = ["BOUNDARY-CLIENT-API"]
        result = threats.validate_model(model)
        self.assertIn("tenant_boundary_missing", {error["code"] for error in result["errors"]})

    def test_unresolved_references_and_unrelated_threats_fail(self) -> None:
        model = fixture()
        model["threats"][0]["asset_ids"] = ["MISSING-ASSET"]
        model["threats"][0]["flow_ids"] = []
        result = threats.validate_model(model)
        self.assertIn("unresolved_reference", {error["code"] for error in result["errors"]})
        model["threats"][0]["asset_ids"] = []
        result_without_target = threats.validate_model(model)
        self.assertIn("threat_without_target", {error["code"] for error in result_without_target["errors"]})

    def test_accepted_threat_requires_tracked_residual_risk(self) -> None:
        model = fixture()
        model["threats"][0]["control_disposition"] = "accepted"
        model["threats"][0]["control_ids"] = []
        result = threats.validate_model(model)
        self.assertIn("threat_without_residual_risk", {error["code"] for error in result["errors"]})

    def test_implemented_threat_cannot_reference_a_planned_control(self) -> None:
        model = fixture()
        model["controls"][0]["status"] = "planned"
        result = threats.validate_model(model)
        self.assertIn("threat_control_status_conflict", {error["code"] for error in result["errors"]})

    def test_schema_enums_and_additional_properties_are_checked(self) -> None:
        model = fixture()
        model["metadata"]["unexpected"] = "value"
        model["threats"][0]["stride"] = "other-category"
        result = threats.validate_model(model)
        codes = {error["code"] for error in result["errors"]}
        self.assertIn("schema_additional_property", codes)
        self.assertIn("schema_enum_mismatch", codes)

    def test_invalid_date_format_fails_schema_validation(self) -> None:
        model = fixture()
        model["metadata"]["created_at"] = "not-a-date"
        result = threats.validate_model(model)
        self.assertIn("schema_date_invalid", {error["code"] for error in result["errors"]})

    def test_rendered_artifacts_include_ids_and_no_user_content(self) -> None:
        model = fixture()
        model["components"][0]["name"] = "ignored secret label"
        diagram = threats.render_diagram(model)
        matrix = threats.render_traceability_matrix(model)
        self.assertIn('C1["CLIENT"]', diagram)
        self.assertNotIn("ignored secret label", diagram)
        self.assertIn("THREAT-BOLA", matrix)
        self.assertNotIn("Authenticated tenant user", matrix)

    def test_duplicate_json_key_error_does_not_echo_value(self) -> None:
        payload = '{"schema_id":"first-secret","schema_id":"second-secret"}'
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "duplicate.json"
            input_path.write_text(payload, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(input_path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate JSON object key", result.stdout)
        self.assertNotIn("first-secret", result.stdout)
        self.assertNotIn("second-secret", result.stdout)

    def test_cli_emits_json_for_incomplete_model_without_calling_it_pass(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), str(ROOT / "examples/threat-model.minimal.json"), "--render"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["validation"], "valid")
        self.assertEqual(parsed["completeness"], "incomplete")
        self.assertIn("mermaid_dfd", parsed["artifacts"])
        self.assertIn("traceability_matrix_markdown", parsed["artifacts"])

    def test_non_object_input_is_invalid_without_exception(self) -> None:
        result = threats.validate_model(["not", "an", "object"])
        self.assertEqual(result["validation"], "invalid")
        self.assertEqual(result["errors"][0]["code"], "root_not_object")

    def test_cli_usage_errors_are_structured_json(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "--unknown"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, "")
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["errors"][0]["code"], "invalid_cli_arguments")


if __name__ == "__main__":
    unittest.main()
