#!/usr/bin/env python3
"""Summarize JUnit XML or Jest-compatible JSON without judging test semantics."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from report_utils import ReportError, parse_test_report, summarize


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="JUnit XML or Jest-compatible JSON report")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument("--show-tests", action="store_true", help="include individual test statuses")
    args = parser.parse_args()
    try:
        records = parse_test_report(args.report)
    except ReportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = {
        "report": str(args.report),
        "format": records[0]["source_format"],
        "summary": summarize(records),
    }
    if args.show_tests:
        result["tests"] = records
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Format: {result['format']}")
        for key, value in result["summary"].items():
            print(f"{key}: {value}")
        if args.show_tests:
            for record in records:
                print(f"{record['status']}: {record['key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
