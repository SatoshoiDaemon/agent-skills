#!/usr/bin/env python3
"""Compare two JUnit XML or Jest-compatible JSON reports by stable test identity."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from report_utils import ReportError, parse_test_report, summarize


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument(
        "--fail-on-new-failures",
        action="store_true",
        help="exit 1 if a test newly fails or errors in the after report",
    )
    args = parser.parse_args()
    try:
        before = parse_test_report(args.before)
        after = parse_test_report(args.after)
    except ReportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    before_format = before[0]["source_format"]
    after_format = after[0]["source_format"]
    if before_format != after_format:
        print("error: report formats differ; compare reports from the same producer format", file=sys.stderr)
        return 2

    old = {record["key"]: record for record in before}
    new = {record["key"]: record for record in after}
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = [
        {"test": key, "before": old[key]["status"], "after": new[key]["status"]}
        for key in sorted(old.keys() & new.keys())
        if old[key]["status"] != new[key]["status"]
    ]
    new_failures = [
        item for item in changed
        if item["before"] not in {"failed", "error"} and item["after"] in {"failed", "error"}
    ]
    result = {
        "format": before_format,
        "before_summary": summarize(before),
        "after_summary": summarize(after),
        "added_tests": added,
        "removed_tests": removed,
        "status_changes": changed,
        "new_failures": new_failures,
        "note": "Identity matching is structural; renamed or duplicate tests can appear as added/removed.",
    }
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("Before:", result["before_summary"])
        print("After: ", result["after_summary"])
        print(f"Added tests: {len(added)}; removed tests: {len(removed)}")
        for item in changed:
            print(f"{item['before']} -> {item['after']}: {item['test']}")
        if not changed:
            print("No status changes for matched tests.")
    return 1 if args.fail_on_new_failures and new_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
