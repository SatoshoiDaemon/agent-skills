#!/usr/bin/env python3
"""Summarize LCOV, Istanbul coverage-final JSON, or Cobertura XML reports."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from typing import Any

MAX_REPORT_BYTES = 50 * 1024 * 1024


class CoverageError(ValueError):
    pass


def read_report(path: Path) -> bytes:
    try:
        size = path.stat().st_size
        if size > MAX_REPORT_BYTES:
            raise CoverageError(f"Report exceeds {MAX_REPORT_BYTES} byte limit")
        return path.read_bytes()
    except OSError as exc:
        raise CoverageError(f"Cannot read report {path}: {exc}") from exc


def number(value: Any, context: str) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CoverageError(f"{context} must be a non-negative number")
    if value < 0 or int(value) != value:
        raise CoverageError(f"{context} must be a non-negative integer")
    return int(value)


def parse_count(raw: str, context: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise CoverageError(f"{context} must be an integer") from exc
    return number(value, context)


def parse_lcov(data: bytes) -> tuple[dict[str, dict[str, Any]], list[str]]:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CoverageError("LCOV report must be UTF-8") from exc
    files: dict[str, dict[str, Any]] = {}
    current: str | None = None
    warnings: list[str] = []

    def entry(path: str) -> dict[str, Any]:
        return files.setdefault(path, {
            "source": "lcov",
            "lines": {},
            "functions": {},
            "branches": {},
            "branch_unknown": 0,
        })

    for line_number, raw in enumerate(text.splitlines(), start=1):
        if raw.startswith("SF:"):
            current = raw[3:]
            if not current:
                raise CoverageError(f"Empty SF path at report line {line_number}")
            entry(current)
        elif raw.startswith("DA:"):
            if current is None:
                raise CoverageError(f"DA record before SF at line {line_number}")
            parts = raw[3:].split(",")
            if len(parts) < 2:
                raise CoverageError(f"Malformed DA record at line {line_number}")
            try:
                source_line = int(parts[0])
            except ValueError as exc:
                raise CoverageError(f"Invalid DA line number at line {line_number}") from exc
            hits = parse_count(parts[1], f"DA hits at line {line_number}")
            if source_line < 1:
                raise CoverageError(f"Invalid DA source line at line {line_number}")
            lines = entry(current)["lines"]
            lines[source_line] = max(lines.get(source_line, 0), hits)
        elif raw.startswith("FNDA:"):
            if current is None:
                raise CoverageError(f"FNDA record before SF at line {line_number}")
            parts = raw[5:].split(",", 1)
            if len(parts) != 2:
                raise CoverageError(f"Malformed FNDA record at line {line_number}")
            hits = parse_count(parts[0], f"FNDA hits at line {line_number}")
            functions = entry(current)["functions"]
            functions[parts[1]] = max(functions.get(parts[1], 0), hits)
        elif raw.startswith("BRDA:"):
            if current is None:
                raise CoverageError(f"BRDA record before SF at line {line_number}")
            parts = raw[5:].split(",")
            if len(parts) != 4:
                raise CoverageError(f"Malformed BRDA record at line {line_number}")
            try:
                source_line = int(parts[0])
                hits = 0 if parts[3] == "-" else parse_count(parts[3], f"BRDA hits at line {line_number}")
            except ValueError as exc:
                raise CoverageError(f"Invalid BRDA count at line {line_number}") from exc
            if source_line < 1 or hits < 0:
                raise CoverageError(f"Invalid BRDA record at line {line_number}")
            branches = entry(current)["branches"]
            key = ":".join(parts[:3])
            branches[key] = max(branches.get(key, 0), hits)
        elif raw == "end_of_record":
            current = None
    if not files:
        raise CoverageError("LCOV report contains no SF records")
    if any(not item["lines"] and not item["branches"] and not item["functions"] for item in files.values()):
        warnings.append("At least one source file has no DA, BRDA, or FNDA records.")
    warnings.append("LCOV branch records with a '-' taken count are treated as uncovered.")
    return files, warnings


def parse_istanbul(data: bytes) -> tuple[dict[str, dict[str, Any]], list[str]]:
    try:
        report = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CoverageError(f"Invalid Istanbul JSON: {exc}") from exc
    if not isinstance(report, dict) or not report:
        raise CoverageError("Istanbul coverage-final JSON must be a non-empty object")
    files: dict[str, dict[str, Any]] = {}
    for key, item in report.items():
        if not isinstance(item, dict):
            raise CoverageError(f"Istanbul file record for {key!r} must be an object")
        path = item.get("path") or key
        if not isinstance(path, str) or not path:
            raise CoverageError("Istanbul file path must be a non-empty string")
        for field in ("s", "f", "b"):
            if not isinstance(item.get(field), dict):
                raise CoverageError(f"Istanbul file record {path!r} must contain object {field!r}")
        statements: dict[str, int] = {}
        statement_map = item.get("statementMap", {})
        if not isinstance(statement_map, dict):
            raise CoverageError(f"Istanbul statementMap for {path!r} must be an object")
        for statement_id, hits in item["s"].items():
            count = number(hits, f"Istanbul statement {statement_id}")
            statement = statement_map.get(statement_id, {})
            start = statement.get("start", {}) if isinstance(statement, dict) else {}
            location = start.get("line") if isinstance(start, dict) else None
            label = f"statement:{statement_id}" + (f"@line:{location}" if location else "")
            statements[label] = count
        functions: dict[str, int] = {}
        function_map = item.get("fnMap", {})
        if not isinstance(function_map, dict):
            raise CoverageError(f"Istanbul fnMap for {path!r} must be an object")
        for function_id, hits in item["f"].items():
            count = number(hits, f"Istanbul function {function_id}")
            fn = function_map.get(function_id, {})
            name = fn.get("name", f"function:{function_id}") if isinstance(fn, dict) else f"function:{function_id}"
            functions[str(name)] = max(functions.get(str(name), 0), count)
        branches: dict[str, int] = {}
        branch_map = item.get("branchMap", {})
        if not isinstance(branch_map, dict):
            raise CoverageError(f"Istanbul branchMap for {path!r} must be an object")
        for branch_id, branch_hits in item["b"].items():
            if not isinstance(branch_hits, list):
                raise CoverageError(f"Istanbul branch {branch_id} counts must be an array")
            branch = branch_map.get(branch_id, {})
            location = branch.get("loc", {}) if isinstance(branch, dict) else {}
            start = location.get("start", {}) if isinstance(location, dict) else {}
            line = start.get("line") if isinstance(start, dict) else None
            for index, hits in enumerate(branch_hits):
                count = number(hits, f"Istanbul branch {branch_id}[{index}]")
                label = f"branch:{branch_id}[{index}]" + (f"@line:{line}" if line else "")
                branches[label] = count
        files[path] = {
            "source": "istanbul",
            "statements": statements,
            "functions": functions,
            "branches": branches,
        }
    return files, [
        "Istanbul statement counts are reported as statements, not source-line coverage.",
        "Istanbul line labels are derived from statementMap locations and may repeat for multiple statements on one line.",
    ]


def parse_cobertura(data: bytes) -> tuple[dict[str, dict[str, Any]], list[str]]:
    declaration_scan = data.upper().replace(b"\x00", b"")
    if b"<!DOCTYPE" in declaration_scan or b"<!ENTITY" in declaration_scan:
        raise CoverageError("DTD and entity declarations are not supported")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise CoverageError(f"Invalid Cobertura XML: {exc}") from exc
    if root.tag != "coverage":
        raise CoverageError(f"Unsupported XML root element: {root.tag}")
    files: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    classes = root.findall(".//class")
    for index, cls in enumerate(classes):
        path = cls.get("filename")
        if not path:
            raise CoverageError("Cobertura class is missing filename")
        file_entry = files.setdefault(path, {
            "source": "cobertura",
            "lines": {},
            "branches": {},
            "functions": {},
            "branch_unknown": 0,
            "branch_aggregate": [0, 0],
        })
        for line in cls.findall("./lines/line"):
            try:
                line_no = int(line.get("number", ""))
                hits = int(line.get("hits", ""))
            except ValueError as exc:
                raise CoverageError(f"Invalid Cobertura line record in {path}") from exc
            if line_no < 1 or hits < 0:
                raise CoverageError(f"Invalid Cobertura line record in {path}")
            file_entry["lines"][line_no] = max(file_entry["lines"].get(line_no, 0), hits)
            if line.get("branch", "").lower() == "true":
                ratio = re.search(r"\((\d+)\s*/\s*(\d+)\)", line.get("condition-coverage", ""))
                if ratio:
                    covered, total = int(ratio.group(1)), int(ratio.group(2))
                    if covered > total:
                        raise CoverageError(f"Invalid Cobertura branch ratio in {path}:{line_no}")
                    file_entry["branch_aggregate"][0] += covered
                    file_entry["branch_aggregate"][1] += total
                else:
                    file_entry["branch_unknown"] += 1
    if not files:
        raise CoverageError("Cobertura XML contains no class elements")
    if any(entry["branch_unknown"] for entry in files.values()):
        warnings.append("Some Cobertura branch lines lack a covered/total condition ratio; those branches are not counted.")
    return files, warnings


def metric(records: dict[str, int]) -> dict[str, Any]:
    total = len(records)
    covered = sum(1 for count in records.values() if count > 0)
    return {
        "covered": covered,
        "total": total,
        "percent": round(covered * 100 / total, 2) if total else None,
        "uncovered": [key for key, count in sorted(records.items()) if count == 0],
    }


def summarize(files: dict[str, dict[str, Any]], source_format: str, warnings: list[str]) -> dict[str, Any]:
    counts: dict[str, dict[str, int]] = defaultdict(dict)
    per_file: dict[str, Any] = {}
    branch_covered = 0
    branch_total = 0
    for path, item in sorted(files.items()):
        metrics: dict[str, Any] = {}
        for key in ("lines", "statements", "functions", "branches"):
            values = item.get(key, {})
            if values:
                if key == "branches" and item.get("branch_aggregate", [0, 0])[1]:
                    covered_count, total_count = item["branch_aggregate"]
                    metrics[key] = {
                        "covered": covered_count,
                        "total": total_count,
                        "percent": round(100 * covered_count / total_count, 2) if total_count else None,
                        "uncovered": None,
                        "uncovered_count": total_count - covered_count,
                        "location_detail": "aggregate only; specific branch outcomes are not identifiable",
                    }
                    branch_covered += covered_count
                    branch_total += total_count
                else:
                    metrics[key] = metric(values)
                    counts[key].update({f"{path}:{name}": hits for name, hits in values.items()})
        if item.get("branch_aggregate", [0, 0])[1] and "branches" not in metrics:
            covered_count, total_count = item["branch_aggregate"]
            metrics["branches"] = {
                "covered": covered_count,
                "total": total_count,
                "percent": round(100 * covered_count / total_count, 2) if total_count else None,
                "uncovered": None,
                "uncovered_count": total_count - covered_count,
                "location_detail": "aggregate only; specific branch outcomes are not identifiable",
            }
            branch_covered += covered_count
            branch_total += total_count
        if item.get("branch_unknown"):
            metrics["branch_records_not_interpreted"] = item["branch_unknown"]
        per_file[path] = metrics
    totals = {key: metric(values) for key, values in counts.items()}
    if branch_total:
        totals["branches"] = {
            "covered": branch_covered,
            "total": branch_total,
            "percent": round(100 * branch_covered / branch_total, 2),
            "uncovered": None,
            "uncovered_count": branch_total - branch_covered,
            "location_detail": "aggregate only; specific branch outcomes are not identifiable",
        }
    if source_format == "cobertura" and branch_total:
        warnings.append("Cobertura condition coverage is aggregated; the specific uncovered branch outcomes cannot be identified from this report.")
    return {
        "format": source_format,
        "files": per_file,
        "totals": totals,
        "warnings": warnings,
        "interpretation": "Execution counts only. This report does not assess assertions, requirement coverage, test-oracle quality, or semantic correctness.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="LCOV, Istanbul coverage-final JSON, or Cobertura XML")
    parser.add_argument("--format", choices=("auto", "lcov", "istanbul", "cobertura"), default="auto")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument("--details", action="store_true", help="list uncovered items per file")
    args = parser.parse_args()
    try:
        data = read_report(args.report)
        fmt = args.format
        if fmt == "auto":
            suffix = args.report.suffix.lower()
            fmt = "cobertura" if suffix == ".xml" else "istanbul" if suffix == ".json" else "lcov"
        if fmt == "lcov":
            files, warnings = parse_lcov(data)
        elif fmt == "istanbul":
            files, warnings = parse_istanbul(data)
        else:
            files, warnings = parse_cobertura(data)
        result = summarize(files, fmt, warnings)
    except CoverageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    print(f"Format: {result['format']}; files: {len(result['files'])}")
    for name, values in result["totals"].items():
        percentage = "n/a" if values["percent"] is None else f"{values['percent']:.2f}%"
        print(f"{name}: {values['covered']}/{values['total']} ({percentage})")
    for warning in result["warnings"]:
        print(f"warning: {warning}")
    if args.details:
        for path, metrics in result["files"].items():
            for name, values in metrics.items():
                if isinstance(values, dict) and values.get("uncovered"):
                    print(f"{path} uncovered {name}: {', '.join(values['uncovered'])}")
    print(result["interpretation"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
