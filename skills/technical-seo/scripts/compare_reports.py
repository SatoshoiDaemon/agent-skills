#!/usr/bin/env python3
"""Compare two JSON reports emitted by audit_static_site.py."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def load_report(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("findings"), list):
        raise ValueError(f"{path} is not a report with a findings array")
    findings: dict[str, dict[str, Any]] = {}
    for item in value["findings"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ValueError(f"{path} contains a finding without a string id")
        if item["id"] in findings:
            raise ValueError(f"{path} contains duplicate finding id {item['id']!r}")
        if item.get("severity") not in SEVERITY_RANK:
            raise ValueError(f"{path} contains an unknown severity for {item['id']!r}")
        findings[item["id"]] = item
    return {"tool": value.get("tool"), "tool_version": value.get("tool_version"), "findings": findings}


def compare(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    old_items = before["findings"]
    new_items = after["findings"]
    old = old_items if isinstance(old_items, dict) else {item["id"]: item for item in old_items}
    new = new_items if isinstance(new_items, dict) else {item["id"]: item for item in new_items}
    introduced = [new[key] for key in sorted(new.keys() - old.keys())]
    resolved = [old[key] for key in sorted(old.keys() - new.keys())]
    changed: list[dict[str, Any]] = []
    unchanged = 0
    for key in sorted(old.keys() & new.keys()):
        previous, current = old[key], new[key]
        fields = ("severity", "classification", "evidence", "affected", "impact", "cause", "recommendation", "validation", "references")
        differences = {field: {"before": previous.get(field), "after": current.get(field)}
                       for field in fields if previous.get(field) != current.get(field)}
        if differences:
            changed.append({"id": key, "changes": differences})
        else:
            unchanged += 1
    elevated = []
    for item in changed:
        old_severity = item["changes"].get("severity", {}).get("before")
        new_severity = item["changes"].get("severity", {}).get("after")
        if old_severity in SEVERITY_RANK and new_severity in SEVERITY_RANK:
            if SEVERITY_RANK[new_severity] < SEVERITY_RANK[old_severity]:
                elevated.append(item["id"])
    return {
        "schema_version": "1.0",
        "tool": "technical-seo-report-comparison",
        "baseline": {"tool": before["tool"], "tool_version": before["tool_version"]},
        "current": {"tool": after["tool"], "tool_version": after["tool_version"]},
        "summary": {"introduced": len(introduced), "resolved": len(resolved), "changed": len(changed), "unchanged": unchanged},
        "introduced": introduced,
        "resolved": resolved,
        "changed": changed,
        "severity_increased_ids": elevated,
        "limitations": [
            "Comparison covers only findings present in the input reports; it does not prove URL coverage, indexation, traffic, or ranking impact.",
            "Ensure both reports use comparable routes, assumptions, and auditor versions before interpreting differences.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--fail-on-new", action="store_true", help="Return exit code 1 when findings are introduced or severity increases")
    args = parser.parse_args(argv)
    try:
        result = compare(load_report(args.baseline), load_report(args.current))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"tool": "technical-seo-report-comparison", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.fail_on_new and (result["introduced"] or result["severity_increased_ids"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
