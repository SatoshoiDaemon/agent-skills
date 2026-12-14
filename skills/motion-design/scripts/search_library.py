#!/usr/bin/env python3
"""Search the curated motion-design reference index without network access."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "assets" / "library" / "index.json"


def search(entries: list[dict[str, Any]], query: str = "", category: str = "", technique: str = "",
           property_name: str = "", visual: str = "", context: str = "") -> list[dict[str, Any]]:
    def contains(values: Any, needle: str) -> bool:
        if not needle:
            return True
        if isinstance(values, list):
            haystack = " ".join(str(v) for v in values)
        else:
            haystack = str(values or "")
        return needle.casefold() in haystack.casefold()
    selected = []
    for entry in entries:
        searchable = " ".join(str(entry.get(k, "")) for k in
                              ("id", "category", "description", "techniques", "properties", "visual_characteristics", "source", "context", "format"))
        if query and query.casefold() not in searchable.casefold():
            continue
        if contains(entry.get("category"), category) and contains(entry.get("techniques"), technique) and \
           contains(entry.get("properties"), property_name) and contains(entry.get("visual_characteristics"), visual) and \
           contains(entry.get("context"), context):
            selected.append(entry)
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(description="Search categorized local motion references")
    parser.add_argument("--query", default="", help="free-text search across descriptive fields")
    parser.add_argument("--category", default="")
    parser.add_argument("--technique", default="")
    parser.add_argument("--property", dest="property_name", default="")
    parser.add_argument("--visual", default="", help="visual characteristic")
    parser.add_argument("--context", default="")
    parser.add_argument("--format", choices=["json", "text"], default="text")
    parser.add_argument("--index", default=str(INDEX), help="alternate local index JSON")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.index).read_text(encoding="utf-8"))
        if data.get("schema_version") != "1.0.0" or not isinstance(data.get("entries"), list):
            raise ValueError("index must have schema_version 1.0.0 and an entries array")
        entries = data["entries"]
        ids = [e.get("id") for e in entries if isinstance(e, dict)]
        if len(ids) != len(entries) or len(ids) != len(set(ids)):
            raise ValueError("all library entries require unique ids")
        matches = search(entries, args.query, args.category, args.technique, args.property_name, args.visual, args.context)
        report = {"schema_version": "1.0.0", "tool": "search-library", "status": "ok", "analysis_kind": "deterministic",
                  "inputs": {"query": args.query, "category": args.category, "technique": args.technique,
                             "property": args.property_name, "visual": args.visual, "context": args.context},
                  "metrics": {"count": len(matches), "matches": matches}, "findings": [],
                  "limitations": ["Searches local metadata only; it does not fetch or inspect linked assets or resolve their current licensing terms."]}
        if args.format == "json":
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            for entry in matches:
                print(f"{entry['id']} [{entry['category']}] — {entry['description']}")
                print(f"  techniques: {', '.join(entry.get('techniques', []))}")
                print(f"  license: {entry.get('license_status')} — {entry.get('license')}")
                print(f"  source: {entry.get('source')}")
            if not matches:
                print("No matches.")
        return 0
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(json.dumps({"schema_version": "1.0.0", "tool": "search-library", "status": "error",
                          "analysis_kind": "deterministic", "inputs": {"index": args.index}, "metrics": {},
                          "findings": [{"code": "LIBRARY_ERROR", "severity": "error", "message": str(exc)}],
                          "limitations": []}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
