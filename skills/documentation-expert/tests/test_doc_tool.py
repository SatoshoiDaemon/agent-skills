import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import doc_tool  # noqa: E402


class DocumentationToolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_inventory_reports_headings_links_code_refs_and_candidates(self):
        self.write("README.md", "# Demo\n\n[Guide](docs/guide.md)\n")
        self.write("docs/guide.md", "# Guide\n\nSee `src/main.py`.\n")
        self.write("docs/generated.md", "# Generated\n\nAuto-generated file. Do not edit.\n")
        self.write("src/main.py", "print('ok')\n")
        result = doc_tool.inventory(self.root)
        by_path = {row["path"]: row for row in result["documents"]}
        self.assertEqual(by_path["docs/guide.md"]["title"], "Guide")
        self.assertIn("src/main.py", by_path["docs/guide.md"]["code_references"])
        self.assertEqual(by_path["docs/guide.md"]["incoming_internal_links"], 1)
        self.assertEqual(by_path["docs/guide.md"]["document_type_candidate"], "unclassified")
        self.assertTrue(by_path["docs/generated.md"]["generated_candidate"])
        self.assertTrue(by_path["docs/generated.md"]["orphan_candidate"])

    def test_link_validator_checks_local_paths_images_anchors_and_renderer(self):
        self.write("README.md", "# Home\n\n[good](docs/page.md#setup-here) [bad](missing.md) ![x](img.png) [anchor](docs/page.md#missing) [external](https://example.com)\n\n| A | B |\n| --- | --- |\n| x | y |\n")
        self.write("docs/page.md", "# Page\n\n## Setup Here\n")
        result = doc_tool.link_check(self.root)
        statuses = [x["status"] for x in result["findings"]]
        self.assertIn("missing_path", statuses)
        self.assertIn("missing_image", statuses)
        self.assertIn("missing_anchor", statuses)
        self.assertIn("renderer_review", statuses)
        self.assertEqual(result["summary"]["external_links_not_checked"], 1)

    def test_link_validator_reports_targets_affected_by_git_moves(self):
        self.write("README.md", "# Home\n\n[Moved guide](docs/old.md)\n")
        with patch.object(doc_tool, "git_renames", return_value=[{"old_path": "docs/old.md", "new_path": "docs/new.md"}]):
            result = doc_tool.link_check(self.root, "gfm", "base", "head")
        move = next(x for x in result["findings"] if x["status"] == "moved_target_candidate")
        self.assertEqual(move["new_path"], "docs/new.md")

    def test_coverage_keeps_explicit_and_heuristic_matches_distinct(self):
        self.write("docs/api.md", "# API\n\n`createAccount` creates an account.\n")
        manifest = self.write("coverage.json", json.dumps({"schema_version": 1, "surfaces": [
            {"id": "createAccount", "kind": "api", "importance": "high", "documents": ["docs/api.md"]},
            {"id": "missingPaymentRetry", "kind": "invariant", "importance": "critical", "documents": []},
        ]}))
        openapi = self.write("openapi.json", json.dumps({"openapi": "3.1.0", "paths": {"/accounts": {"post": {"operationId": "createAccount", "responses": {}}}}}))
        result = doc_tool.coverage(self.root, manifest, [openapi])
        statuses = [x["status"] for x in result["findings"]]
        self.assertIn("explicitly_mapped_needs_content_review", statuses)
        self.assertIn("candidate_gap", statuses)
        self.assertIn("heuristic_mention_needs_review", statuses)
        self.assertEqual(result["supported_structured_inputs"], ["JSON coverage manifest schema v1", "JSON OpenAPI/Swagger paths"])

    def test_drift_finds_only_heuristic_candidates(self):
        self.write("src/routes.ts", 'router.get("/current", handler)\nconst key = process.env.CURRENT_KEY;\n')
        self.write("src/schema.prisma", "model CurrentModel { id String }\n")
        self.write("package.json", json.dumps({"scripts": {"test": "vitest"}}))
        self.write("docs/contracts.md", "# Contracts\n\nGET /removed\n\nOLD_KEY=old\n\nmodel RemovedModel\n\nRun `npm run missing`.\n")
        result = doc_tool.drift(self.root)
        self.assertTrue(result["findings"])
        self.assertTrue(all(x["heuristic"] and x["status"] == "possible_stale_reference" for x in result["findings"]))
        kinds = {x["kind"] for x in result["findings"]}
        self.assertTrue({"route", "environment_variable", "model_or_symbol", "package_command"}.issubset(kinds))

    def test_drift_covers_schema_events_dependencies_files_and_configuration(self):
        self.write("package.json", json.dumps({"name": "demo", "version": "1.0.0", "scripts": {"test": "vitest"}, "dependencies": {"demo-lib": "1.0.0"}}))
        self.write("schemas/current.schema.json", json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:demo:current", "title": "CurrentSchema", "type": "object", "properties": {"retryLimit": {"type": "integer"}}}))
        self.write("contracts/events.json", json.dumps({"asyncapi": "3.1.0", "channels": {"account-created": {"address": "account-created"}}, "operations": {"publishAccount": {"operationId": "publishAccountEvent"}}}))
        self.write("docs/drift.md", "# Drift\n\nThe `demo-lib@2.0.0` package is required.\n\nEvent: account-removed\n\nSchema: OldSchema\n\nUse configuration key oldOption.\n\nSee `old-schema.json`.\n")
        result = doc_tool.drift(self.root)
        kinds = {x["kind"] for x in result["findings"]}
        self.assertTrue({"dependency_version", "event_or_channel", "schema_name", "configuration_key", "file_or_schema_reference"}.issubset(kinds))

    def test_drift_resolves_document_relative_links_and_avoids_prose_false_positives(self):
        self.write("contracts/openapi.json", json.dumps({"openapi": "3.1.0", "paths": {}}))
        self.write("src/accounts.py", "ACCOUNT_REGION = 'local'\n")
        self.write("docs/api.md", "# API\n\nSee [`../contracts/openapi.json`](../contracts/openapi.json).\n")
        self.write("docs/configuration.md", "# Configuration\n\nThe service reads ACCOUNT_REGION. The configuration guide explains it.\nSee [`../src/accounts.py`](../src/accounts.py).\n")
        result = doc_tool.drift(self.root)
        self.assertNotIn("file_or_schema_reference", {item["kind"] for item in result["findings"]})
        self.assertNotIn("configuration_key", {item["kind"] for item in result["findings"]})

    def test_graph_uses_source_link_targets_and_excludes_document_links_from_code_edges(self):
        self.write("README.md", "# Home\n\n[API](docs/api.md)\n")
        self.write("docs/api.md", "# API\n\nSee [`../contracts/openapi.json`](../contracts/openapi.json).\n")
        self.write("contracts/openapi.json", "{}\n")
        result = doc_tool.graph(self.root)
        code_edges = [edge for edge in result["edges"] if edge["kind"] == "code_reference"]
        self.assertEqual(code_edges, [{"from": "docs/api.md", "to": "contracts/openapi.json", "kind": "code_reference"}])

    def test_impact_separates_explicit_map_possible_candidates_and_unmatched_docs(self):
        self.write("src/accounts.py", "# source\n")
        self.write("docs/accounts.md", "# Accounts\nThe account flow uses `accounts`.\n")
        self.write("docs/security.md", "# Security\nNo account behavior.\n")
        mapping = self.write("map.json", json.dumps({"schema_version": 1, "sources": {"src/accounts.py": ["docs/api.md"]}}))
        self.write("docs/api.md", "# API\n")
        result = doc_tool.impact(self.root, ["src/accounts.py"], mapping, None, None)
        self.assertEqual(result["confirmed_impacts"][0]["document"], "docs/api.md")
        self.assertIn("docs/accounts.md", {x["document"] for x in result["possible_impacts"]})
        self.assertIn("docs/security.md", {x["document"] for x in result["reviewed_not_affected"]})

    def test_impact_reports_broken_explicit_document_mapping(self):
        self.write("src/a.py", "pass\n")
        mapping = self.write("map.json", json.dumps({"schema_version": 1, "sources": {"src/a.py": ["docs/missing.md"]}}))
        result = doc_tool.impact(self.root, ["src/a.py"], mapping, None, None)
        self.assertEqual(result["summary"]["broken_mappings"], 1)
        self.assertEqual(result["findings"][0]["status"], "broken_document_map")

    def test_example_validator_parses_without_executing_and_marks_unsupported(self):
        self.write("docs/examples.md", "# Examples\n\n```python\nprint('safe')\n```\n\n```json\n{\"ok\": true}\n```\n\n```sql\nDROP TABLE demo;\n```\n\n```json\n{broken}\n```\n")
        result = doc_tool.validate_examples(self.root, timeout=1, execute_safe=False)
        statuses = [x["status"] for x in result["findings"]]
        self.assertEqual(statuses, ["valid", "valid", "not_verifiable", "invalid"])
        self.assertIn("not executed", result["findings"][0]["method"])
        self.assertFalse(result["execution_enabled"])

    def test_safe_shell_execution_is_opt_in_narrow_and_effect_gated(self):
        self.write("docs/examples.md", "# Examples\n\n```bash effect=none\necho hello\n```\n\n```bash effect=external\necho should-not-run\n```\n\n```bash effect=none\nrm -rf /\n```\n")
        result = doc_tool.validate_examples(self.root, timeout=1, execute_safe=True)
        if not __import__("shutil").which("bash"):
            self.skipTest("bash is not installed")
        self.assertEqual(result["findings"][0]["status"], "executed")
        self.assertEqual(result["findings"][0]["detail"], "hello")
        self.assertNotEqual(result["findings"][1]["status"], "executed")
        self.assertIn("outside the safe allowlist", result["findings"][2]["detail"])

    def test_terminology_auditor_flags_alias_deprecated_acronym_and_collisions(self):
        self.write("docs/terms.md", "# Terms\n\nUse project space and old workspace. ADR records decisions.\n")
        glossary = self.write("terms.json", json.dumps({"schema_version": 1, "terms": [
            {"canonical": "workspace", "aliases": ["project space"], "deprecated": ["old workspace"], "acronym": None, "case_sensitive": False, "notes": ""},
            {"canonical": "Architecture Decision Record", "aliases": [], "deprecated": [], "acronym": "ADR", "case_sensitive": True, "notes": ""},
            {"canonical": "different name", "aliases": ["project space"], "deprecated": [], "acronym": None, "case_sensitive": False, "notes": ""},
        ]}))
        result = doc_tool.audit_terms(self.root, glossary)
        statuses = {x["status"] for x in result["findings"]}
        self.assertIn("term_usage", statuses)
        self.assertIn("acronym_may_be_undefined", statuses)
        self.assertIn("glossary_collision", statuses)

    def test_graph_reports_cycles_orphans_and_code_references(self):
        self.write("README.md", "# Home\n\n[Page A](docs/a.md)\n")
        self.write("docs/a.md", "# A\n\n[Page B](b.md)\nSee `src/a.py`.\n")
        self.write("docs/b.md", "# B\n\n[Page A](a.md)\n")
        self.write("docs/orphan.md", "# Orphan\n")
        self.write("src/a.py", "pass\n")
        result = doc_tool.graph(self.root)
        self.assertGreaterEqual(result["summary"]["cycles"], 1)
        self.assertIn("docs/orphan.md", {x["path"] for x in result["nodes"] if x["orphan_candidate"]})
        self.assertTrue(any(x["kind"] == "code_reference" for x in result["edges"]))

    def test_graph_uses_source_maps_and_component_manifests(self):
        self.write("README.md", "# Home\n")
        self.write("docs/api.md", "# API\n")
        self.write("src/api.json", "{}\n")
        mapping = self.write("map.json", json.dumps({"schema_version": 1, "sources": {"src/api.json": ["docs/api.md"]}}))
        manifest = self.write("coverage.json", json.dumps({"schema_version": 1, "surfaces": [{"id": "accounts-api", "kind": "api", "importance": "high", "source": "src/api.json", "documents": ["docs/api.md"]}]}))
        result = doc_tool.graph(self.root, mapping, manifest)
        self.assertEqual(result["canonical_source_candidates"], ["src/api.json"])
        self.assertEqual(result["component_nodes"][0]["name"], "accounts-api")
        kinds = {edge["kind"] for edge in result["edges"]}
        self.assertIn("source_of_document", kinds)
        self.assertIn("component_documented_by", kinds)

    def test_evidence_validator_checks_paths_ids_and_unverified_claims(self):
        self.write("src/real.py", "pass\n")
        evidence = self.write("evidence.json", json.dumps({"schema_version": 1, "repository_revision": "WORKTREE", "claims": [
            {"id": "good", "statement": "Fact", "classification": "implemented", "status": "verified", "refs": [{"path": "src/real.py", "kind": "implementation"}]},
            {"id": "good", "statement": "Unknown", "classification": "hypothesis", "status": "verified", "refs": []},
            {"id": "bad-path", "statement": "Missing", "classification": "tested", "status": "unverified", "refs": [{"path": "src/missing.py", "kind": "test"}]},
            {"id": "wrong-line", "statement": "Check line", "classification": "observed", "status": "unverified", "refs": [{"path": "src/real.py", "kind": "implementation", "line_start": 9}]},
            {"id": "outside", "statement": "External", "classification": "observed", "status": "unverified", "refs": [{"path": "../outside.py", "kind": "other"}]},
        ]}))
        result = doc_tool.validate_evidence(self.root, evidence)
        statuses = {x["status"] for x in result["findings"]}
        self.assertIn("duplicate_claim_id", statuses)
        self.assertIn("verified_without_evidence", statuses)
        self.assertIn("missing_reference_path", statuses)
        self.assertIn("reference_outside_root", statuses)
        self.assertIn("unverified_claim", statuses)
        self.assertIn("reference_line_out_of_range", statuses)
        self.assertFalse(result["summary"]["semantic_claims_verified"])

    def test_evidence_validator_checks_revision_path_compatibility(self):
        self.write("src/current.py", "pass\n")
        evidence = self.write("evidence.json", json.dumps({"schema_version": 1, "repository_revision": "map-revision", "claims": [
            {"id": "historical", "statement": "Historical fact", "classification": "historical", "status": "historical", "refs": [{"path": "src/current.py", "kind": "git", "revision": "source-revision"}]}
        ]}))
        with patch.object(doc_tool, "git_revision_exists", return_value=True), patch.object(doc_tool, "git_path_exists", return_value=False):
            result = doc_tool.validate_evidence(self.root, evidence)
        statuses = {x["status"] for x in result["findings"]}
        self.assertIn("missing_reference_at_revision", statuses)
        self.assertIn("revision_differs_from_map", statuses)

    def test_report_consolidates_without_quality_score(self):
        one = self.write("one.json", json.dumps({"tool": "links", "findings": [{"status": "missing_path", "target": "x"}]}))
        two = self.write("two.json", json.dumps({"tool": "terms", "findings": [{"status": "deprecated", "term": "old"}]}))
        result = doc_tool.quality_report([one, two])
        self.assertEqual(result["summary"]["findings"], 2)
        self.assertNotIn("score", result["summary"])
        self.assertEqual(set(result["categories"]), {"missing_path", "deprecated"})

    def test_cli_emits_parseable_json(self):
        self.write("README.md", "# Demo\n")
        script = Path(doc_tool.__file__)
        result = subprocess.run([sys.executable, str(script), "inventory", str(self.root)], capture_output=True, text=True, check=True)
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["tool"], "inventory")
        self.assertEqual(parsed["summary"]["documents"], 1)


if __name__ == "__main__":
    unittest.main()
