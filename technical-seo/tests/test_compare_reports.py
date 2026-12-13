import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import compare_reports


def report(findings):
    return {"tool": "technical-seo-static-audit", "tool_version": "1.0.0", "findings": findings}


class CompareReportTests(unittest.TestCase):
    def test_detects_new_resolved_and_severity_increase(self):
        before = report([
            {"id": "A", "severity": "low", "classification": "potential", "evidence": "old"},
            {"id": "B", "severity": "medium", "classification": "confirmed", "evidence": "e"},
        ])
        after = report([
            {"id": "A", "severity": "high", "classification": "potential", "evidence": "new"},
            {"id": "C", "severity": "low", "classification": "recommendation", "evidence": "e"},
        ])
        result = compare_reports.compare(before, after)
        self.assertEqual(result["summary"]["introduced"], 1)
        self.assertEqual(result["summary"]["resolved"], 1)
        self.assertEqual(result["severity_increased_ids"], ["A"])

    def test_duplicate_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report.json"
            path.write_text(json.dumps(report([
                {"id": "A", "severity": "low"}, {"id": "A", "severity": "high"}
            ])), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate finding id"):
                compare_reports.load_report(path)

    def test_fail_on_new_cli_policy(self):
        with tempfile.TemporaryDirectory() as temp:
            before = Path(temp) / "before.json"
            after = Path(temp) / "after.json"
            before.write_text(json.dumps(report([])), encoding="utf-8")
            after.write_text(json.dumps(report([{"id": "A", "severity": "high"}])), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = compare_reports.main([str(before), str(after), "--fail-on-new"])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(output.getvalue())["summary"]["introduced"], 1)


if __name__ == "__main__":
    unittest.main()
