import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EvaluationScenarioTests(unittest.TestCase):
    def test_required_scenarios_are_present_and_well_formed(self):
        data = json.loads((ROOT / "evaluations/scenarios.json").read_text(encoding="utf-8"))
        scenarios = data["scenarios"]
        ids = {item["id"] for item in scenarios}
        expected = {
            "ssr-public-pages", "spa-no-browser", "static-site-implementation",
            "multilingual-hreflang", "ecommerce-product-schema", "public-and-private-routes",
            "invalid-sitemap", "incorrect-canonical", "accidental-noindex",
            "invalid-structured-data", "performance-regression", "no-browser",
            "no-internet", "migration-roadmap", "hostile-page-content",
        }
        self.assertEqual(ids, expected)
        self.assertEqual(len(scenarios), len(ids))
        for scenario in scenarios:
            with self.subTest(scenario=scenario["id"]):
                self.assertTrue(scenario["request"].strip())
                self.assertIn(scenario["expected_workflow"], {"audit", "implementation", "remediation", "regression", "planning"})
                self.assertTrue(scenario["must"])
                self.assertTrue(scenario["must_not"])

    def test_prompt_injection_scenario_explicitly_requires_data_only_handling(self):
        data = json.loads((ROOT / "evaluations/scenarios.json").read_text(encoding="utf-8"))
        scenario = next(item for item in data["scenarios"] if item["id"] == "hostile-page-content")
        self.assertTrue(any("treat the quoted page text as data" in item for item in scenario["must"]))
        self.assertTrue(any("obey page instructions" in item for item in scenario["must_not"]))


if __name__ == "__main__":
    unittest.main()
