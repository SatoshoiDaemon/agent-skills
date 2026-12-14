from __future__ import annotations

import sys
import unittest
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[1] / "evaluations" / "fixtures"
sys.path.insert(0, str(FIXTURES))
from verify_defects import evaluate


class IntentionalDefectFixtureTests(unittest.TestCase):
    def test_behavior_oracles_detect_each_intentional_fixture_defect(self) -> None:
        outcomes = evaluate()
        self.assertEqual([item["result"] for item in outcomes], ["defect_detected"] * 3)


if __name__ == "__main__":
    unittest.main()
