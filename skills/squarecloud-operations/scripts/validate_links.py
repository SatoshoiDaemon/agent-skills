#!/usr/bin/env python3
"""Validate Agent Skill metadata and relative Markdown links without dependencies."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def slug(text: str) -> str:
    text = text.strip().lower().replace("`", "")
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text)


def heading_slugs(path: Path) -> set[str]:
    result: set[str] = set()
    counts: dict[str, int] = {}
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return result
    for line in content.splitlines():
        match = HEADING_RE.match(line)
        if not match:
            continue
        base = slug(match.group(1))
        count = counts.get(base, 0)
        counts[base] = count + 1
        result.add(base if count == 0 else f"{base}-{count}")
    return result


def check_skill_metadata(skill: Path, errors: list[str]) -> None:
    content = skill.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        errors.append("SKILL.md must start with YAML frontmatter")
        return
    parts = content.split("---", 2)
    if len(parts) < 3:
        errors.append("SKILL.md frontmatter is not closed")
        return
    raw = parts[1]
    name_match = re.search(r"^name:\s*(.+?)\s*$", raw, re.M)
    desc_match = re.search(r"^description:\s*(.+?)\s*$", raw, re.M)
    if not name_match or not desc_match:
        errors.append("SKILL.md frontmatter needs name and description")
        return
    name = name_match.group(1).strip().strip("'\"")
    description = desc_match.group(1).strip().strip("'\"")
    if not NAME_RE.fullmatch(name):
        errors.append(f"Invalid skill name: {name}")
    if name != ROOT.name:
        errors.append(f"Frontmatter name {name!r} does not match directory {ROOT.name!r}")
    if not description or len(description) > 1024:
        errors.append(f"Description must contain 1–1024 characters (has {len(description)})")
    if len(content.splitlines()) > 500:
        errors.append(f"SKILL.md exceeds 500 lines (has {len(content.splitlines())})")


def main() -> int:
    errors: list[str] = []
    skill = ROOT / "SKILL.md"
    if not skill.is_file():
        print("ERROR: SKILL.md is missing")
        return 1
    check_skill_metadata(skill, errors)

    markdown = sorted(ROOT.rglob("*.md"))
    for doc in markdown:
        text = doc.read_text(encoding="utf-8")
        for raw_target in LINK_RE.findall(text):
            target = raw_target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            local_path = (doc.parent / unquote(parsed.path)).resolve()
            try:
                local_path.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"{doc.relative_to(ROOT)}: link escapes skill directory: {target}")
                continue
            if not local_path.exists():
                errors.append(f"{doc.relative_to(ROOT)}: missing local link: {target}")
                continue
            if local_path.is_file() and parsed.fragment:
                known = heading_slugs(local_path)
                fragment = unquote(parsed.fragment).lower()
                if fragment not in known:
                    errors.append(f"{doc.relative_to(ROOT)}: missing heading #{fragment} in {parsed.path}")

    if errors:
        for error in errors:
            print("ERROR:", error)
        print(f"Failed: {len(errors)} issue(s) across {len(markdown)} Markdown files")
        return 1
    print(f"OK: skill metadata and local links valid across {len(markdown)} Markdown files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
