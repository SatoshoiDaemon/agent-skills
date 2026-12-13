#!/usr/bin/env python3
"""Check structural completeness of a CSV requirements-to-tests traceability matrix."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

MAX_INPUT_BYTES = 10 * 1024 * 1024
REQUIRED_COLUMNS = {
    "requirementidversion",
    "requirementoracceptancerule",
    "invariantcontract",
    "risk",
    "behaviorstatetransition",
    "testid",
    "oracleandexpectedeffect",
    "executionevidencedate",
    "gapassumption",
}
CORE_COLUMNS = {
    "requirementidversion": "Requirement ID/version",
    "testid": "Test ID",
    "oracleandexpectedeffect": "Oracle and expected effect",
}


def normalize_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path, help="CSV with the columns shown in the template")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    args = parser.parse_args()
    try:
        if args.matrix.stat().st_size > MAX_INPUT_BYTES:
            raise ValueError(f"Input exceeds {MAX_INPUT_BYTES} byte limit")
        with args.matrix.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames:
                raise ValueError("CSV has no header row")
            normalized_headers = [normalize_header(name) for name in reader.fieldnames if name]
            if len(normalized_headers) != len(set(normalized_headers)):
                raise ValueError("CSV has duplicate headers after case/punctuation normalization")
            names = {normalize_header(name): name for name in reader.fieldnames if name}
            missing = sorted(REQUIRED_COLUMNS - set(names))
            if missing:
                raise ValueError(f"Missing required structural columns: {', '.join(missing)}")
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    seen: set[tuple[str, str]] = set()
    valid_pairs = 0
    for row_number, row in enumerate(rows, start=2):
        if row.get(None):
            errors.append(f"row {row_number}: more cells than header columns")
        values = {
            canonical: (row.get(original) or "").strip()
            for canonical, original in names.items()
        }
        if not any(values.values()):
            warnings.append(f"row {row_number}: empty row")
            continue
        for canonical, label in CORE_COLUMNS.items():
            if not values.get(canonical):
                errors.append(f"row {row_number}: missing {label}")
        req = values.get("requirementidversion", "")
        test = values.get("testid", "")
        if req and test:
            pair = (req, test)
            if pair in seen:
                warnings.append(f"row {row_number}: duplicate requirement/test pair {req!r}, {test!r}")
            seen.add(pair)
            valid_pairs += 1
        if not values.get("executionevidencedate"):
            warnings.append(f"row {row_number}: no execution evidence recorded")
        if not values.get("risk"):
            warnings.append(f"row {row_number}: no risk recorded")
    if not rows:
        warnings.append("CSV contains a header but no data rows")

    result = {
        "input": str(args.matrix),
        "structural_rows": len(rows),
        "requirement_test_pairs": valid_pairs,
        "errors": errors,
        "warnings": warnings,
        "note": "This checks CSV structure and selected non-empty fields only. It does not verify that requirements, tests, or oracles are semantically correct.",
    }
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Rows: {len(rows)}; populated requirement/test pairs: {valid_pairs}")
        for message in errors:
            print(f"error: {message}")
        for message in warnings:
            print(f"warning: {message}")
        print(result["note"])
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
