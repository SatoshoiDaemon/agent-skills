#!/usr/bin/env python3
"""Summarize Stryker mutation-testing-report.json without judging mutant equivalence."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

MAX_REPORT_BYTES = 50 * 1024 * 1024
KNOWN_STATUSES = {
    "killed": "killed",
    "survived": "survived",
    "nocoverage": "no_coverage",
    "no coverage": "no_coverage",
    "timeout": "timeout",
    "timedout": "timeout",
    "compileerror": "compile_error",
    "runtimeerror": "runtime_error",
    "ignored": "ignored",
    "pending": "pending",
}


class MutationReportError(ValueError):
    pass


def parse_report(path: Path) -> tuple[Counter[str], list[dict[str, Any]]]:
    try:
        if path.stat().st_size > MAX_REPORT_BYTES:
            raise MutationReportError(f"Report exceeds {MAX_REPORT_BYTES} byte limit")
        report = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise MutationReportError(f"Cannot read report {path}: {exc}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MutationReportError(f"Invalid JSON report: {exc}") from exc
    if not isinstance(report, dict) or not isinstance(report.get("files"), dict):
        raise MutationReportError(
            "Unsupported JSON; expected a Stryker mutation report with a files object"
        )
    schema_version = report.get("schemaVersion")
    if not isinstance(schema_version, str) or not re.fullmatch(r"[12](?:\.\d+){0,2}", schema_version):
        raise MutationReportError("Expected mutation report schemaVersion with major version 1 or 2")
    if not isinstance(report.get("thresholds"), dict):
        raise MutationReportError("Stryker report is missing thresholds object")
    counts: Counter[str] = Counter()
    mutants: list[dict[str, Any]] = []
    for file_path, file_record in report["files"].items():
        if not isinstance(file_path, str) or not isinstance(file_record, dict):
            raise MutationReportError("Stryker files entries must map file paths to objects")
        if not isinstance(file_record.get("language"), str) or not isinstance(file_record.get("source"), str):
            raise MutationReportError(f"Stryker file record {file_path!r} is missing language or source")
        file_mutants = file_record.get("mutants")
        if not isinstance(file_mutants, list):
            raise MutationReportError(f"Stryker file record {file_path!r} is missing mutants array")
        for mutant in file_mutants:
            if not isinstance(mutant, dict):
                raise MutationReportError(f"Mutants in {file_path!r} must be objects")
            raw_status = mutant.get("status")
            if not isinstance(raw_status, str):
                raise MutationReportError(f"Mutant in {file_path!r} has no string status")
            normalized = raw_status.lower().replace("_", "").strip()
            status = KNOWN_STATUSES.get(normalized) or KNOWN_STATUSES.get(raw_status.lower().strip())
            if status is None:
                counts["unrecognized_status"] += 1
                status = f"unrecognized:{raw_status}"
            else:
                counts[status] += 1
            location = mutant.get("location", {})
            start = location.get("start", {}) if isinstance(location, dict) else {}
            line = start.get("line") if isinstance(start, dict) else None
            mutants.append({
                "file": file_path,
                "line": line,
                "mutator": mutant.get("mutatorName"),
                "replacement": mutant.get("replacement"),
                "status": status,
                "status_reason": mutant.get("statusReason"),
                "covered_by": mutant.get("coveredBy"),
            })
    return counts, mutants


def scores(counts: Counter[str]) -> dict[str, Any]:
    killed = counts["killed"]
    timeout = counts["timeout"]
    survived = counts["survived"]
    no_coverage = counts["no_coverage"]
    detected = killed + timeout
    all_valid = detected + survived + no_coverage
    covered = detected + survived
    return {
        "detected_mutants": detected,
        "score_all_valid_percent": round(100 * detected / all_valid, 2) if all_valid else None,
        "score_covered_percent": round(100 * detected / covered, 2) if covered else None,
        "all_valid_denominator": all_valid,
        "covered_denominator": covered,
        "formula_note": "Counts are derived from recognized Stryker statuses. Timeouts count as detected to match the documented Stryker score; error/ignored/unrecognized states are shown separately and excluded.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Stryker mutation-testing-report.json")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument("--show-mutants", action="store_true", help="list survivors and untested/error cases")
    args = parser.parse_args()
    try:
        counts, mutants = parse_report(args.report)
    except MutationReportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = {
        "report": str(args.report),
        "counts": dict(sorted(counts.items())),
        "scores": scores(counts),
        "review_candidates": [
            mutant for mutant in mutants
            if mutant["status"] in {
                "survived", "no_coverage", "timeout", "compile_error",
                "runtime_error", "ignored", "pending"
            } or mutant["status"].startswith("unrecognized:")
        ],
        "interpretation": "A mutation score describes this report's scope and operators. Survivors are investigation candidates; this parser cannot determine behavioral relevance or equivalence.",
    }
    if not args.show_mutants:
        result.pop("review_candidates")
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        for key, value in result["counts"].items():
            print(f"{key}: {value}")
        score = result["scores"]
        print(f"score (all valid): {score['score_all_valid_percent']}%")
        print(f"score (covered only): {score['score_covered_percent']}%")
        print(score["formula_note"])
        if args.show_mutants:
            for item in result["review_candidates"]:
                print(
                    f"{item['status']}: {item['file']}:{item['line']} "
                    f"{item['mutator']} -> {item['replacement']}"
                )
        print(result["interpretation"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
