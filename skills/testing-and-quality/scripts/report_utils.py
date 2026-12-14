"""Strict parsers for explicitly supported test-result report formats."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

MAX_REPORT_BYTES = 50 * 1024 * 1024


class ReportError(ValueError):
    """A report is malformed, unsupported, or exceeds safety limits."""


def _read_bytes(path: Path) -> bytes:
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise ReportError(f"Cannot read report {path}: {exc}") from exc
    if size > MAX_REPORT_BYTES:
        raise ReportError(f"Report exceeds {MAX_REPORT_BYTES} byte limit: {path}")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise ReportError(f"Cannot read report {path}: {exc}") from exc


def _load_json(path: Path) -> Any:
    data = _read_bytes(path)
    try:
        return json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ReportError(f"Invalid JSON report {path}: {exc}") from exc


def _safe_xml(path: Path) -> ET.Element:
    data = _read_bytes(path)
    upper = data.upper().replace(b"\x00", b"")
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ReportError("DTD and entity declarations are not supported")
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise ReportError(f"Invalid XML report {path}: {exc}") from exc


def _unique_keys(records: list[dict[str, Any]]) -> None:
    counts: Counter[str] = Counter()
    for record in records:
        base = record["key"]
        counts[base] += 1
        if counts[base] > 1:
            record["key"] = f"{base}#{counts[base]}"


def parse_junit(path: Path) -> list[dict[str, Any]]:
    root = _safe_xml(path)
    if root.tag not in {"testsuite", "testsuites"}:
        raise ReportError(f"Unsupported JUnit XML root element: {root.tag}")
    records: list[dict[str, Any]] = []
    for case in root.iter("testcase"):
        name = case.attrib.get("name", "").strip()
        classname = case.attrib.get("classname", "").strip()
        if not name:
            raise ReportError("JUnit testcase is missing its name attribute")
        failure = case.find("failure") is not None
        error = case.find("error") is not None
        skipped = case.find("skipped") is not None
        if error:
            status = "error"
        elif failure:
            status = "failed"
        elif skipped:
            status = "skipped"
        else:
            status = "passed"
        raw_time = case.attrib.get("time")
        try:
            duration = float(raw_time) if raw_time is not None else None
        except ValueError:
            duration = None
        key = f"{classname}::{name}" if classname else name
        records.append({
            "key": key,
            "name": name,
            "classname": classname,
            "status": status,
            "duration_seconds": duration,
            "source_format": "junit-xml",
        })
    if not records:
        raise ReportError("JUnit XML contains no testcase elements")
    _unique_keys(records)
    return records


def _normalize_jest_status(value: Any) -> str:
    if not isinstance(value, str):
        raise ReportError("Jest-compatible assertion result is missing string status")
    value = value.lower()
    if value in {"passed", "pass"}:
        return "passed"
    if value in {"failed", "failure", "fail"}:
        return "failed"
    if value in {"pending", "todo", "disabled", "skipped", "skip"}:
        return "skipped"
    raise ReportError(f"Unsupported Jest-compatible test status: {value}")


def parse_jest_json(path: Path) -> list[dict[str, Any]]:
    report = _load_json(path)
    if not isinstance(report, dict) or not isinstance(report.get("testResults"), list):
        raise ReportError(
            "Unsupported JSON result; expected a Jest-compatible object with testResults"
        )
    records: list[dict[str, Any]] = []
    for suite in report["testResults"]:
        if not isinstance(suite, dict):
            raise ReportError("Jest-compatible testResults entries must be objects")
        suite_name = suite.get("name") or suite.get("testFilePath") or ""
        assertions = suite.get("assertionResults")
        if not isinstance(assertions, list):
            raise ReportError("Jest-compatible suite is missing assertionResults array")
        for assertion in assertions:
            if not isinstance(assertion, dict):
                raise ReportError("Jest-compatible assertionResults entries must be objects")
            title = assertion.get("fullName")
            if not isinstance(title, str) or not title.strip():
                ancestor = assertion.get("ancestorTitles", [])
                leaf = assertion.get("title") or assertion.get("name")
                if not isinstance(ancestor, list) or not all(
                    isinstance(item, str) for item in ancestor
                ):
                    ancestor = []
                title = " ".join([*ancestor, leaf]) if isinstance(leaf, str) else ""
            if not title.strip():
                raise ReportError("Jest-compatible assertion result is missing a stable name")
            status = _normalize_jest_status(assertion.get("status"))
            records.append({
                "key": f"{suite_name}::{title}" if suite_name else title,
                "name": title,
                "classname": suite_name,
                "status": status,
                "duration_seconds": None,
                "source_format": "jest-compatible-json",
            })
    if not records:
        raise ReportError("Jest-compatible report contains no assertion results")
    _unique_keys(records)
    return records


def parse_test_report(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix in {".xml"}:
        return parse_junit(path)
    if suffix in {".json"}:
        return parse_jest_json(path)
    raise ReportError("Supported test result inputs are JUnit XML and Jest-compatible JSON")


def summarize(records: list[dict[str, Any]]) -> dict[str, int]:
    counts = Counter(record["status"] for record in records)
    return {
        "total": len(records),
        "passed": counts["passed"],
        "failed": counts["failed"],
        "error": counts["error"],
        "skipped": counts["skipped"],
    }
