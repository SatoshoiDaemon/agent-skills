#!/usr/bin/env python3
"""Validate this skill's required frontmatter and local Markdown links."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MAX_SKILL_MD_BYTES = 2 * 1024 * 1024
PLACEHOLDERS = ("TODO: replace", "insert description here", "your instructions here")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path, help="skill directory containing SKILL.md")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    args = parser.parse_args()
    root = args.skill_dir.resolve()
    skill_file = root / "SKILL.md"
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_file.is_file():
        errors.append("Required SKILL.md is missing")
        content = ""
    else:
        try:
            if skill_file.stat().st_size > MAX_SKILL_MD_BYTES:
                raise ValueError(f"SKILL.md exceeds {MAX_SKILL_MD_BYTES} byte limit")
            content = skill_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            errors.append(f"Cannot read SKILL.md: {exc}")
            content = ""

    name = ""
    description = ""
    if content:
        if not content.startswith("---\n"):
            errors.append("SKILL.md must begin with YAML frontmatter delimited by ---")
        else:
            pieces = content.split("---", 2)
            if len(pieces) < 3:
                errors.append("YAML frontmatter closing delimiter is missing")
            else:
                frontmatter = pieces[1]
                fields: dict[str, str] = {}
                for line_number, line in enumerate(frontmatter.splitlines(), start=2):
                    if not line.strip():
                        continue
                    if line[:1].isspace() or ":" not in line:
                        errors.append(
                            f"Frontmatter line {line_number} is outside the supported scalar-field subset"
                        )
                        continue
                    key, value = line.split(":", 1)
                    key = key.strip()
                    value = value.strip().strip("\"'")
                    if key in fields:
                        errors.append(f"Duplicate frontmatter key: {key}")
                    fields[key] = value
                name = fields.get("name", "")
                description = fields.get("description", "")
                if not name:
                    errors.append("Frontmatter name is required")
                elif not NAME_RE.fullmatch(name):
                    errors.append("Frontmatter name must be lowercase alphanumeric words separated by single hyphens")
                if name and name != root.name:
                    errors.append(f"Frontmatter name {name!r} must match directory {root.name!r}")
                if not description:
                    errors.append("Frontmatter description is required")
                elif len(description) > 1024:
                    errors.append("Frontmatter description exceeds 1024 characters")
        for placeholder in PLACEHOLDERS:
            if placeholder in content.lower():
                errors.append(f"Unfinished scaffold placeholder found: {placeholder}")

    markdown_files = sorted(root.rglob("*.md"))
    broken_links: list[str] = []
    for markdown in markdown_files:
        try:
            text = markdown.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"Cannot read {markdown.relative_to(root)}: {exc}")
            continue
        for target in LINK_RE.findall(text):
            target = target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith("//") or not parsed.path:
                continue
            local = (markdown.parent / parsed.path).resolve()
            try:
                local.relative_to(root)
            except ValueError:
                errors.append(
                    f"Relative link escapes skill directory: {markdown.relative_to(root)} -> {target}"
                )
                continue
            if not local.exists():
                broken_links.append(f"{markdown.relative_to(root)} -> {target}")
    errors.extend(f"Broken local Markdown link: {item}" for item in broken_links)

    if not (root / "scripts").is_dir():
        warnings.append("No scripts directory")
    result = {
        "skill": name,
        "directory": str(root),
        "markdown_files": len(markdown_files),
        "errors": errors,
        "warnings": warnings,
        "scope": "Structural validation only; this does not establish behavioral quality or Agent Skills host compatibility.",
    }
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Skill: {name or root.name}; Markdown files: {len(markdown_files)}")
        for message in errors:
            print(f"error: {message}")
        for message in warnings:
            print(f"warning: {message}")
        if not errors:
            print("Structural checks passed.")
        print(result["scope"])
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
