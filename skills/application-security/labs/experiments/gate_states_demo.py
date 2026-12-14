#!/usr/bin/env python3
"""Reproduce PASS/FAIL/INCOMPLETE gate states with current synthetic evidence."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from appsec.assessment import evaluate_gate  # noqa: E402
from appsec.common import BASE  # noqa: E402


def stamp(value: datetime) -> str:
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def fresh_assessment(filename: str, now: datetime) -> dict:
    data = json.loads((BASE / "examples" / filename).read_text(encoding="utf-8"))
    assessed_at = now - timedelta(seconds=1)
    observed_at = assessed_at - timedelta(seconds=1)
    valid_until = now + timedelta(minutes=5)
    data["assessed_at"] = stamp(assessed_at)
    for record in [*data.get("required_checks", []), *data.get("findings", [])]:
        for evidence in record.get("evidence", []):
            evidence["observed_at"] = stamp(observed_at)
            evidence["valid_until"] = stamp(valid_until)
            evidence["max_age_seconds"] = 600
    return data


def main() -> int:
    now = datetime.now(timezone.utc)
    cases = {
        "assessment.pass.json": "PASS",
        "assessment.fail.json": "FAIL",
        "assessment.incomplete.json": "INCOMPLETE",
    }
    results = []
    for filename, expected in cases.items():
        report = evaluate_gate(fresh_assessment(filename, now), source_root=BASE / "examples")
        results.append({"fixture": filename, "expected": expected, "status": report["status"], "exit_code": report["exit_code"]})
    matched = all(row["status"] == row["expected"] for row in results)
    print(json.dumps({
        "experiment": "synthetic-gate-state-demonstration",
        "status": "PASS" if matched else "FAIL",
        "cases": results,
        "limitations": [
            "Evidence timestamps are refreshed in memory; fixture files are not modified.",
            "Evidence and artifact content remain synthetic and prove nothing about a real target.",
            "The gate decision depends on the local system clock being accurate within its documented tolerance.",
        ],
    }, indent=2, sort_keys=True))
    return 0 if matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
