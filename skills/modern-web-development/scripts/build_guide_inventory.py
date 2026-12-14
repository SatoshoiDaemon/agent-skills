#!/usr/bin/env python3
"""Create a searchable CSV inventory of every preserved upstream guide."""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_README = ROOT / "references/upstream/source-snapshot-README.md"
SOURCE_GUIDES = ROOT / "references/upstream/source-guides"
CASE_LINK_RE = re.compile(
    r"GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/([^/)]+)/([^/)]+)\.md"
)
FIELD_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$")


def frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}
    values: dict[str, str] = {}
    feature_ids: list[str] = []
    collecting_features = False
    for line in lines[1:end]:
        match = FIELD_RE.match(line)
        if match and not line[0].isspace():
            key, value = match.groups()
            values[key] = value.strip().strip("'\"")
            collecting_features = key == "web-feature-ids"
            continue
        if collecting_features:
            item = re.match(r"\s*-\s*([A-Za-z0-9_-]+)", line)
            if item:
                feature_ids.append(item.group(1))
            elif line and not line[0].isspace():
                collecting_features = False
    if feature_ids:
        values["web-feature-ids-parsed"] = ",".join(feature_ids)
    return values


def build_inventory() -> list[dict[str, str]]:
    readme = SOURCE_README.read_text(encoding="utf-8")
    published = set(CASE_LINK_RE.findall(readme))
    rows: list[dict[str, str]] = []
    for guide in sorted(SOURCE_GUIDES.rglob("guide.md")):
        relative = guide.relative_to(SOURCE_GUIDES)
        category = relative.parts[0]
        slug = guide.parent.name
        case_id = (category, slug)
        metadata = frontmatter(guide)
        text = guide.read_text(encoding="utf-8")
        lines = text.splitlines()
        body = lines
        if lines and lines[0].strip() == "---":
            try:
                body = lines[next(i for i in range(1, len(lines)) if lines[i].strip() == "---") + 1:]
            except StopIteration:
                body = []
        title = next(
            (line[2:].strip() for line in body if line.startswith("# ")),
            metadata.get("name", slug),
        )
        draft = metadata.get("draft", "")
        status = "published" if case_id in published else (f"draft:{draft}" if draft else "unlisted")
        case_files = sorted(
            path.relative_to(guide.parent).as_posix()
            for path in guide.parent.rglob("*")
            if path.is_file()
        )
        rows.append({
            "id": f"{category}/{slug}",
            "category": category,
            "slug": slug,
            "title": title,
            "description": metadata.get("description", ""),
            "status": status,
            "web_feature_ids": metadata.get("web-feature-ids-parsed", ""),
            "guide_sha256": hashlib.sha256(guide.read_bytes()).hexdigest(),
            "source_files": ";".join(case_files),
        })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="CSV destination; defaults to the archived guide inventory")
    args = parser.parse_args()
    rows = build_inventory()
    output = args.output or ROOT / "references/upstream/guide-inventory.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "id", "category", "slug", "title", "description", "status",
        "web_feature_ids", "guide_sha256", "source_files",
    ]
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    published_count = sum(row["status"] == "published" for row in rows)
    print(f"{len(rows)} source guides indexed; {published_count} are in the published README catalog")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

