from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_matrix

ROOT = Path(__file__).resolve().parent


class ExperimentMatrixTests(unittest.TestCase):
    @staticmethod
    def load(name: str) -> dict:
        return json.loads((ROOT / name).read_text(encoding="utf-8"))

    def test_monthly_scenarios_are_labeled_and_flag_over_budget(self) -> None:
        result = run_matrix.simulate(self.load("monthly-budget.json"))
        self.assertEqual(result["evidence_class"], "simulated")
        indexed = {(x["workload_id"], x["architecture_id"]): x for x in result["results"]}
        self.assertFalse(indexed[("low-frequency", "repeated-build-hosted")]["budget_exceeded"])
        self.assertTrue(indexed[("central-frequency", "promote-plus-affected-tests-and-cache")]["budget_exceeded"])
        self.assertTrue(indexed[("spike-frequency", "repeated-build-hosted")]["budget_exceeded"])

    def test_tradeoff_matrix_exposes_distinct_cost_and_feedback_metrics(self) -> None:
        result = run_matrix.simulate(self.load("architecture-tradeoffs.json"))
        rows = {(x["workload_id"], x["architecture_id"]): x for x in result["results"]}
        steady = lambda arch: rows[("steady", arch)]
        self.assertGreater(steady("fragmented-parallel")["estimated_computed_minutes"], steady("consolidated-parallel")["estimated_computed_minutes"])
        self.assertEqual(steady("fragmented-parallel")["developer_feedback_elapsed_minutes"], steady("consolidated-parallel")["developer_feedback_elapsed_minutes"])
        self.assertGreater(steady("sequential-checks")["developer_feedback_elapsed_minutes"], steady("consolidated-parallel")["developer_feedback_elapsed_minutes"])
        self.assertEqual(steady("sequential-checks")["estimated_billable_minutes"], steady("consolidated-parallel")["estimated_billable_minutes"])
        self.assertLess(steady("promoted-artifact")["estimated_billable_minutes"], steady("repeated-build")["estimated_billable_minutes"])
        self.assertAlmostEqual(steady("hybrid-isolated-runners")["estimated_computed_minutes"],
                               steady("consolidated-parallel")["estimated_computed_minutes"])
        hybrid = steady("hybrid-isolated-runners")
        self.assertGreater(hybrid["estimated_computed_minutes"], hybrid["estimated_billable_minutes"])
        self.assertGreater(hybrid["estimated_self_hosted_operating_cost"], 0)
        architectures = {a["id"]: a for a in self.load("architecture-tradeoffs.json")["architectures"]}
        def pipeline(architecture: str, pipeline_id: str) -> dict:
            return next(p for p in architectures[architecture]["pipelines"] if p["id"] == pipeline_id)
        self.assertEqual(pipeline("cold-cache-full-suite", "deploy")["jobs"],
                         pipeline("warm-cache-full-suite", "deploy")["jobs"])
        self.assertEqual(pipeline("warm-cache-full-suite", "deploy")["jobs"],
                         pipeline("warm-cache-affected-tests", "deploy")["jobs"])

    def test_cycles_and_missing_self_hosted_cost_are_rejected(self) -> None:
        data = self.load("monthly-budget.json")
        data["workloads"] = [data["workloads"][0]]
        pipeline = data["architectures"][0]["pipelines"][0]
        pipeline["jobs"][0]["needs"] = ["tests"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            run_matrix.simulate(data)

        data = self.load("architecture-tradeoffs.json")
        data["workloads"] = [data["workloads"][0]]
        job = data["architectures"][-1]["pipelines"][1]["jobs"][0]
        del job["cost_per_compute_minute"]
        with self.assertRaisesRegex(ValueError, "cost_per_compute_minute"):
            run_matrix.simulate(data)

    def test_inaccurate_evidence_label_cannot_be_called_measured(self) -> None:
        data = self.load("monthly-budget.json")
        data["evidence_class"] = "measured"
        with self.assertRaisesRegex(ValueError, "does not accept measured-result claims"):
            run_matrix.simulate(data)


if __name__ == "__main__":
    unittest.main()
