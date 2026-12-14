"""Offline catalog search, lightweight schema validation, and standalone HTML cards."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

from common import ROOT, emit_json


CATALOG_DIR = ROOT / "catalog"
REQUIRED = {"id", "name", "category", "description", "tags", "intent", "parameters", "suitability", "validation", "provenance"}
VALID_CATEGORIES = {"easing", "entrance", "exit", "transition", "camera-motion", "visual-effect", "composition", "sound-effect", "metaphor", "style-preset", "choreography", "recipe"}
ALLOWED_FIELDS = REQUIRED | {"duration_seconds", "requirements", "compatibility", "examples"}


def load_entries() -> tuple[list[dict[str, Any]], list[str]]:
    entries: list[dict[str, Any]] = []
    errors: list[str] = []
    for path in sorted(CATALOG_DIR.rglob("*.json")):
        if path.name == "schema.json":
            continue
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
            continue
        rows = document.get("entries") if isinstance(document, dict) else None
        if not isinstance(rows, list):
            errors.append(f"{path.relative_to(ROOT)}: top-level object must contain an entries array")
            continue
        entries.extend(rows)
    return entries, errors


def validate(entries: list[dict[str, Any]], load_errors: list[str]) -> list[str]:
    errors = list(load_errors)
    seen: set[str] = set()
    for index, entry in enumerate(entries):
        prefix = f"entries[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: expected object")
            continue
        for key in sorted(REQUIRED - entry.keys()):
            errors.append(f"{prefix}: missing required field {key!r}")
        for key in sorted(entry.keys() - ALLOWED_FIELDS):
            errors.append(f"{prefix}: additional property {key!r} is not allowed by the catalog schema")
        eid = entry.get("id")
        if isinstance(eid, str):
            if eid in seen:
                errors.append(f"{prefix}: duplicate id {eid!r}")
            seen.add(eid)
            if eid != eid.lower() or not all(part and part.replace("-", "").replace("_", "").isalnum() for part in eid.split(".")):
                errors.append(f"{prefix}: id must use stable lowercase dotted/kebab-case tokens")
            if not re.fullmatch(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", eid):
                errors.append(f"{prefix}: id does not match the catalog schema pattern")
        for field in ("name", "description", "intent"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                errors.append(f"{prefix}: {field} must be a non-empty string")
        if entry.get("category") not in VALID_CATEGORIES:
            errors.append(f"{prefix}: unknown category {entry.get('category')!r}")
        if not isinstance(entry.get("tags"), list) or not all(isinstance(tag, str) for tag in entry.get("tags", [])):
            errors.append(f"{prefix}: tags must be an array of strings")
        elif len(set(entry["tags"])) != len(entry["tags"]):
            errors.append(f"{prefix}: tags must be unique strings")
        if not isinstance(entry.get("parameters"), dict):
            errors.append(f"{prefix}: parameters must be an object")
        if not isinstance(entry.get("validation"), list) or not entry.get("validation") or not all(isinstance(x, str) for x in entry.get("validation", [])):
            errors.append(f"{prefix}: validation must be a non-empty array of strings")
        if "requirements" in entry and (not isinstance(entry["requirements"], list) or not all(isinstance(x, str) for x in entry["requirements"])):
            errors.append(f"{prefix}: requirements must be an array of strings")
        if "compatibility" in entry and (not isinstance(entry["compatibility"], list) or not all(isinstance(x, str) for x in entry["compatibility"])):
            errors.append(f"{prefix}: compatibility must be an array of strings")
        if "examples" in entry and (not isinstance(entry["examples"], list) or not all(isinstance(x, dict) for x in entry["examples"])):
            errors.append(f"{prefix}: examples must be an array of objects")
        suitability = entry.get("suitability")
        if not isinstance(suitability, dict) or not {"good_for", "avoid_when"}.issubset(suitability) or not all(isinstance(suitability.get(k), list) and all(isinstance(x, str) for x in suitability[k]) for k in ("good_for", "avoid_when")):
            errors.append(f"{prefix}: suitability requires good_for and avoid_when arrays of strings")
        provenance = entry.get("provenance")
        if isinstance(provenance, dict) and not {"kind", "source"}.issubset(provenance):
            errors.append(f"{prefix}: provenance requires kind and source")
        elif isinstance(provenance, dict) and (provenance.get("kind") not in {"original", "adapted", "reference"} or not isinstance(provenance.get("source"), str)):
            errors.append(f"{prefix}: provenance kind/source has an invalid value")
        elif isinstance(provenance, dict) and any(key in provenance and not isinstance(provenance[key], str) for key in ("license", "notes")):
            errors.append(f"{prefix}: provenance license/notes must be strings when present")
        duration = entry.get("duration_seconds")
        if duration is not None and (not isinstance(duration, dict) or any(type(duration.get(field)) not in (int, float) or duration[field] < 0 for field in ("min", "typical", "max"))):
            errors.append(f"{prefix}: duration_seconds must provide non-negative min/typical/max numbers")
    return errors


def _cmd_validate(args: argparse.Namespace) -> int:
    entries, load_errors = load_entries()
    errors = validate(entries, load_errors)
    emit_json({"valid": not errors, "entry_count": len(entries), "category_counts": _counts(entries), "errors": errors}, args.out)
    return 1 if errors else 0


def _counts(entries: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in entries:
        category = str(item.get("category", "unknown"))
        counts[category] = counts.get(category, 0) + 1
    return dict(sorted(counts.items()))


def _cmd_search(args: argparse.Namespace) -> int:
    if args.limit < 1 or args.limit > 1000:
        print("--limit must be between 1 and 1000", file=sys.stderr)
        return 2
    entries, load_errors = load_entries()
    errors = validate(entries, load_errors)
    if errors:
        print("catalog has validation errors; run `catalog validate`", file=sys.stderr)
        return 1
    query = (args.query or "").casefold()
    tags = {x.casefold() for x in (args.tag or [])}
    results = []
    for item in entries:
        haystack = " ".join([item.get("id", ""), item.get("name", ""), item.get("description", ""), item.get("intent", ""), *item.get("tags", [])]).casefold()
        if query and query not in haystack:
            continue
        if args.category and item["category"] != args.category:
            continue
        item_tags = {str(x).casefold() for x in item.get("tags", [])}
        if tags and not tags.issubset(item_tags):
            continue
        results.append(item)
    results = results[:args.limit]
    if args.html:
        cards = []
        for entry in results:
            cards.append(f"<article><small>{html.escape(entry['category'])} · {html.escape(entry['id'])}</small><h2>{html.escape(entry['name'])}</h2><p>{html.escape(entry['description'])}</p><p><b>Intenção:</b> {html.escape(entry['intent'])}</p><p class='tags'>{html.escape(', '.join(entry.get('tags', [])))}</p></article>")
        page = "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>Motion Graphics Catalog</title><style>body{font:16px/1.5 system-ui;background:#111827;color:#e5e7eb;margin:2rem;max-width:1100px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:1rem}article{padding:1rem;border:1px solid #475569;border-radius:.75rem;background:#1f2937}small,.tags{color:#94a3b8}</style><h1>Motion Graphics Catalog</h1><main>" + "\n".join(cards) + "</main>\n"
        Path(args.html).write_text(page, encoding="utf-8")
        emit_json({"result_count": len(results), "html": str(Path(args.html)), "categories": _counts(results)}, args.out)
    else:
        emit_json({"result_count": len(results), "entries": results}, args.out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search and validate the local motion-graphics catalog")
    sub = parser.add_subparsers(dest="command", required=True)
    valid = sub.add_parser("validate", help="validate IDs, required fields, and catalog relationships")
    valid.add_argument("--out")
    valid.set_defaults(handler=_cmd_validate)
    search = sub.add_parser("search", help="search without loading the catalog into prompt context")
    search.add_argument("--query", "-q")
    search.add_argument("--category", choices=sorted(VALID_CATEGORIES))
    search.add_argument("--tag", action="append")
    search.add_argument("--limit", type=int, default=50)
    search.add_argument("--html", help="write a standalone searchable-result card page")
    search.add_argument("--out")
    search.set_defaults(handler=_cmd_search)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
