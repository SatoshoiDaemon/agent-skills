from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import analyze_coverage
import analyze_mutations
import report_utils


class CoverageTests(unittest.TestCase):
    def test_lcov_reports_uncovered_line_and_branch(self) -> None:
        source = b"""TN:
SF:src/rules.ts
DA:1,1
DA:2,0
FNDA:1,allow
BRDA:2,0,0,1
BRDA:2,0,1,0
end_of_record
"""
        files, warnings = analyze_coverage.parse_lcov(source)
        report = analyze_coverage.summarize(files, "lcov", warnings)
        self.assertEqual(report["totals"]["lines"]["uncovered"], ["src/rules.ts:2"])
        self.assertEqual(report["totals"]["branches"]["uncovered"], ["src/rules.ts:2:0:1"])

    def test_istanbul_reports_statements_not_line_metric(self) -> None:
        source = json.dumps({
            "/src/a.ts": {
                "path": "/src/a.ts",
                "statementMap": {"0": {"start": {"line": 3}}, "1": {"start": {"line": 4}}},
                "s": {"0": 1, "1": 0},
                "fnMap": {"0": {"name": "run"}},
                "f": {"0": 0},
                "branchMap": {"0": {"loc": {"start": {"line": 4}}}},
                "b": {"0": [1, 0]},
            }
        }).encode()
        files, warnings = analyze_coverage.parse_istanbul(source)
        report = analyze_coverage.summarize(files, "istanbul", warnings)
        self.assertNotIn("lines", report["totals"])
        self.assertEqual(report["totals"]["statements"]["covered"], 1)
        self.assertEqual(
            report["totals"]["branches"]["uncovered"],
            ["/src/a.ts:branch:0[1]@line:4"],
        )

    def test_cobertura_reports_aggregate_without_inventing_branch_identity(self) -> None:
        source = b"""<?xml version="1.0"?>
<coverage><packages><package><classes><class filename="src/a.py">
<lines>
<line number="1" hits="1"/>
<line number="2" hits="1" branch="true" condition-coverage="50% (1/2)"/>
</lines>
</class></classes></package></packages></coverage>"""
        files, warnings = analyze_coverage.parse_cobertura(source)
        report = analyze_coverage.summarize(files, "cobertura", warnings)
        branches = report["totals"]["branches"]
        self.assertEqual((branches["covered"], branches["total"]), (1, 2))
        self.assertIsNone(branches["uncovered"])
        self.assertIn("specific uncovered branch outcomes", " ".join(report["warnings"]))

    def test_malformed_lcov_counter_is_reported_cleanly(self) -> None:
        with self.assertRaises(analyze_coverage.CoverageError):
            analyze_coverage.parse_lcov(b"SF:src/a.ts\nDA:1,nope\nend_of_record\n")

    def test_malformed_istanbul_shape_is_rejected(self) -> None:
        with self.assertRaises(analyze_coverage.CoverageError):
            analyze_coverage.parse_istanbul(b'{"a.ts":{"s":[]}}')

    def test_cobertura_rejects_entity_declarations(self) -> None:
        source = b'<!DOCTYPE coverage [<!ENTITY x "x">]><coverage/>'
        with self.assertRaises(analyze_coverage.CoverageError):
            analyze_coverage.parse_cobertura(source)

    def test_cobertura_rejects_utf16_entity_declarations(self) -> None:
        source = '<!DOCTYPE coverage [<!ENTITY x "x">]><coverage/>'.encode("utf-16")
        with self.assertRaises(analyze_coverage.CoverageError):
            analyze_coverage.parse_cobertura(source)

    def test_coverage_cli_emits_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "coverage.info"
            path.write_text("SF:src/a.ts\nDA:1,1\nend_of_record\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "analyze_coverage.py"), str(path), "--json"],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["totals"]["lines"]["covered"], 1)


class MutationTests(unittest.TestCase):
    def test_score_formulas_and_error_exclusion(self) -> None:
        counts = analyze_mutations.Counter({
            "killed": 2,
            "survived": 1,
            "no_coverage": 1,
            "timeout": 1,
            "runtime_error": 1,
        })
        result = analyze_mutations.scores(counts)
        self.assertEqual(result["score_all_valid_percent"], 60.0)
        self.assertEqual(result["score_covered_percent"], 75.0)
        self.assertEqual(result["all_valid_denominator"], 5)

    def test_rejects_arbitrary_json_without_stryker_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text('{"mutationScore": 100}', encoding="utf-8")
            with self.assertRaises(analyze_mutations.MutationReportError):
                analyze_mutations.parse_report(path)

    def test_parses_supported_stryker_report_and_reports_pending(self) -> None:
        report = {
            "schemaVersion": "2.0.0",
            "thresholds": {"high": 80, "low": 60},
            "files": {
                "src/rules.ts": {
                    "language": "typescript",
                    "source": "export const ok = true;",
                    "mutants": [
                        {
                            "id": "1",
                            "mutatorName": "BooleanLiteral",
                            "replacement": "false",
                            "location": {"start": {"line": 1, "column": 20}},
                            "status": "Survived",
                        },
                        {
                            "id": "2",
                            "mutatorName": "EqualityOperator",
                            "replacement": ">",
                            "location": {"start": {"line": 2, "column": 1}},
                            "status": "Pending",
                        },
                    ],
                }
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mutation-testing-report.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            counts, mutants = analyze_mutations.parse_report(path)
        self.assertEqual(counts["survived"], 1)
        self.assertEqual(counts["pending"], 1)
        self.assertEqual(len(mutants), 2)

    def test_mutation_cli_emits_json(self) -> None:
        report = {
            "schemaVersion": "1.0.0",
            "thresholds": {"high": 80, "low": 60},
            "files": {
                "a.js": {
                    "language": "javascript",
                    "source": "const x = true;",
                    "mutants": [{
                        "id": "1",
                        "mutatorName": "BooleanLiteral",
                        "location": {"start": {"line": 1, "column": 10}},
                        "status": "Killed",
                    }],
                }
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mutation.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "analyze_mutations.py"), str(path), "--json"],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["scores"]["score_all_valid_percent"], 100.0)


class TestReportTests(unittest.TestCase):
    def test_junit_counts_outcomes_and_duplicate_names(self) -> None:
        xml = b"""<testsuites><testsuite>
<testcase classname="rules" name="boundary" time="0.1"/>
<testcase classname="rules" name="boundary"><failure message="wrong"/></testcase>
<testcase classname="api" name="denied"><skipped/></testcase>
</testsuite></testsuites>"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "junit.xml"
            path.write_bytes(xml)
            rows = report_utils.parse_test_report(path)
        self.assertEqual([row["status"] for row in rows], ["passed", "failed", "skipped"])
        self.assertEqual(rows[1]["key"], "rules::boundary#2")

    def test_junit_rejects_dtd(self) -> None:
        xml = b'<!DOCTYPE testsuite [<!ENTITY x "x">]><testsuite><testcase name="x"/></testsuite>'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "junit.xml"
            path.write_bytes(xml)
            with self.assertRaises(report_utils.ReportError):
                report_utils.parse_test_report(path)

    def test_junit_rejects_utf16_dtd(self) -> None:
        xml = '<!DOCTYPE testsuite [<!ENTITY x "x">]><testsuite><testcase name="x"/></testsuite>'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "junit.xml"
            path.write_bytes(xml.encode("utf-16"))
            with self.assertRaises(report_utils.ReportError):
                report_utils.parse_test_report(path)

    def test_jest_compatible_json(self) -> None:
        report = {
            "testResults": [{
                "name": "rules.test.js",
                "assertionResults": [
                    {"fullName": "fees minimum", "status": "passed"},
                    {"fullName": "fees denied", "status": "failed"},
                    {"fullName": "fees pending", "status": "pending"},
                ],
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            rows = report_utils.parse_test_report(path)
        self.assertEqual([row["status"] for row in rows], ["passed", "failed", "skipped"])

    def test_analyze_results_cli_emits_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "junit.xml"
            path.write_text(
                "<testsuite><testcase name='ok'/><testcase name='bad'><failure/></testcase></testsuite>",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "analyze_test_results.py"), str(path), "--json"],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["summary"]["failed"], 1)

    def test_compare_cli_fails_on_new_failure(self) -> None:
        before = "<testsuite><testcase classname='x' name='a'/></testsuite>"
        after = "<testsuite><testcase classname='x' name='a'><failure/></testcase></testsuite>"
        with tempfile.TemporaryDirectory() as directory:
            old = Path(directory) / "before.xml"
            new = Path(directory) / "after.xml"
            old.write_text(before, encoding="utf-8")
            new.write_text(after, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "compare_test_reports.py"),
                 str(old), str(new), "--json", "--fail-on-new-failures"],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["new_failures"][0]["after"], "failed")


class StructuralValidatorTests(unittest.TestCase):
    def test_skill_validator_passes_current_skill(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_skill.py"), str(ROOT), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["errors"], [])

    def test_traceability_cli_accepts_template_columns(self) -> None:
        header = (
            "Requirement ID/version,Requirement or acceptance rule,Invariant/contract,Risk,"
            "Behavior/state/transition,Test ID,Oracle and expected effect,"
            "Execution evidence/date,Gap/assumption\n"
        )
        row = "R-1,Allow,Active,High,Submit,T-1,Stored result,run 1,none\n"
        with tempfile.TemporaryDirectory() as directory:
            matrix = Path(directory) / "matrix.csv"
            matrix.write_text(header + row, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_traceability.py"), str(matrix), "--json"],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["requirement_test_pairs"], 1)

    def test_traceability_cli_rejects_missing_columns(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            matrix = Path(directory) / "bad.csv"
            matrix.write_text("requirement,test\nR-1,T-1\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_traceability.py"), str(matrix)],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing required structural columns", result.stderr)

    def test_skill_validator_rejects_bad_frontmatter_and_link(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "bad-skill"
            root.mkdir()
            (root / "SKILL.md").write_text(
                "---\nname: Bad Name\ndescription:\n---\n[missing](nope.md)\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_skill.py"), str(root)],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Frontmatter name", result.stdout)
        self.assertIn("Broken local Markdown link", result.stdout)


if __name__ == "__main__":
    unittest.main()
