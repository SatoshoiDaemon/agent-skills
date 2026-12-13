#!/usr/bin/env python3
"""Search the bundled icon, emoji, and game-icon corpus without network access."""

import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
INDEX = SKILL_ROOT / "library/index.json"


def norm(value):
    return str(value or "").casefold().replace("_", " ").replace("-", " ").strip()


def record_text(record):
    fields = [record.get(key, "") for key in ("name", "source", "family", "type", "category", "style", "variant", "license")]
    for key in ("tags", "concepts", "function", "context", "emotion", "expression"):
        value = record.get(key, [])
        fields.extend(value if isinstance(value, list) else [value])
    return norm(" ".join(map(str, fields)))


def matches(record, query="", filters=None):
    filters = filters or {}
    searchable = record_text(record)
    terms = [term for term in norm(query).split() if term]
    if terms:
        available_terms = set(searchable.split())
        if not all(term in available_terms or any(value.startswith(term) for value in available_terms) for term in terms):
            return False
    for key, wanted in filters.items():
        if not wanted:
            continue
        available = record.get(key, "")
        if isinstance(available, list):
            available = " ".join(map(str, available))
        if norm(wanted) not in norm(available):
            return False
    return True


def rank(record, query):
    q = norm(query)
    if not q:
        return 0
    name = norm(record.get("name"))
    tags = norm(" ".join(record.get("tags", [])))
    tokens = set(name.split())
    tag_tokens = set(tags.split())
    query_terms = q.split()
    exact_name = all(term in tokens for term in query_terms)
    exact_tag = all(term in tag_tokens for term in query_terms)
    name_prefix = all(any(value.startswith(term) for value in tokens) for term in query_terms)
    tag_prefix = all(any(value.startswith(term) for value in tag_tokens) for term in query_terms)
    return (100 if name == q else 0) + (50 if exact_name else 0) + (20 if name_prefix else 0) + (10 if exact_tag or tag_prefix else 0)


def load_records(index=INDEX):
    data = json.loads(Path(index).read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or not isinstance(data.get("records"), list):
        raise ValueError("unsupported or malformed library index")
    return data["records"]


def search_records(records, query="", filters=None, limit=30):
    result = [record for record in records if matches(record, query, filters)]
    result.sort(key=lambda item: (-rank(item, query), item.get("name", "").casefold(), item.get("source", ""), item.get("path", "")))
    return result[:limit]


def gallery(records, output, title):
    cards = []
    for row in records:
        asset = (SKILL_ROOT / "library" / row["path"]).resolve()
        try:
            raw = asset.read_bytes()
        except OSError:
            continue
        if asset.suffix.lower() == ".svg":
            src = "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")
        else:
            src = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
        label = html.escape(f'{row.get("name", "")} · {row.get("source", "")} · {row.get("style", "")}')
        meta = html.escape(f'{row.get("type", "")} | {row.get("license", "")}')
        cards.append(f'<article><div class="image"><img loading="lazy" src="{src}" alt=""></div><strong>{label}</strong><small>{meta}</small><code>{html.escape(row["path"])}</code></article>')
    page = f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{html.escape(title)}</title>
<style>body{{font:15px system-ui,sans-serif;background:#f2f4f1;color:#20302a;margin:24px}}h1{{font-size:1.4rem}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}}article{{background:white;border:1px solid #d6ddd8;border-radius:12px;padding:10px;min-width:0}}.image{{height:104px;display:grid;place-items:center;background:linear-gradient(135deg,#f4f6f4,#e7ece8);border-radius:8px;margin-bottom:8px}}img{{max-width:90px;max-height:90px;object-fit:contain}}strong,small,code{{display:block;overflow-wrap:anywhere}}small{{margin-top:4px;color:#52615a}}code{{font-size:10px;margin-top:6px;color:#53665b}}</style>
<h1>{html.escape(title)} ({len(cards)} resultados)</h1><main>{''.join(cards)}</main></html>'''
    Path(output).write_text(page, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="free-text search over names, concepts, categories, and tags")
    parser.add_argument("--concept", help="concept or synonym")
    parser.add_argument("--category", help="category filter")
    parser.add_argument("--tag", help="tag filter")
    parser.add_argument("--type", help="asset type: icon, emoji, or game-icon")
    parser.add_argument("--style", help="style filter")
    parser.add_argument("--variant", help="weight, size, or variant filter")
    parser.add_argument("--family", help="family or source filter")
    parser.add_argument("--source", help="source collection filter")
    parser.add_argument("--license", help="license filter")
    parser.add_argument("--function", help="function or intended operation")
    parser.add_argument("--context", help="context such as interface, chat, or game")
    parser.add_argument("--emotion", help="emoji emotion filter")
    parser.add_argument("--expression", help="emoji expression filter")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--format", choices=("table", "json", "paths"), default="table")
    parser.add_argument("--gallery", type=Path, help="write a standalone offline HTML gallery")
    parser.add_argument("--index", type=Path, default=INDEX, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit must be positive")
    query = args.query or args.concept or ""
    filters = {key: value for key, value in {
        "category": args.category, "tags": args.tag, "style": args.style,
        "family": args.family, "source": args.source, "license": args.license,
        "type": args.type, "variant": args.variant, "function": args.function,
        "context": args.context, "emotion": args.emotion, "expression": args.expression,
    }.items() if value}
    try:
        records = search_records(load_records(args.index), query, filters, args.limit)
        if args.gallery:
            gallery(records, args.gallery, query or "Local iconography library")
        if args.format == "json":
            print(json.dumps(records, ensure_ascii=False, indent=2))
        elif args.format == "paths":
            for record in records:
                print(SKILL_ROOT / "library" / record["path"])
        else:
            for record in records:
                print(f'{record["name"]} [{record["source"]}/{record["style"]}] — {record["type"]}, {record["license"]}\n  {record["path"]}')
            print(f"\n{len(records)} resultado(s)" + (f"; galeria: {args.gallery}" if args.gallery else ""), file=sys.stderr)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Search failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
