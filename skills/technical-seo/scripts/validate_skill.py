#!/usr/bin/env python3
"""Validate the portable technical-seo skill package and relative Markdown links."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)


def markdown_files(root: Path) -> list[Path]:
    resolved_root = root.resolve()
    files = []
    for path in root.rglob("*.md"):
        try:
            if path.is_file() and path.resolve().is_relative_to(resolved_root):
                files.append(path)
        except OSError:
            continue
    return sorted(files)


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    skill_path = root / "SKILL.md"
    if not root.is_dir():
        return [f"Skill directory does not exist: {root}"]
    if not skill_path.is_file():
        return ["Required SKILL.md is missing."]
    skill_text = skill_path.read_text(encoding="utf-8")
    lines = skill_text.splitlines()
    if len(lines) > 500:
        errors.append(f"SKILL.md has {len(lines)} lines; maximum is 500.")
    if not lines or lines[0].strip() != "---":
        errors.append("SKILL.md must start with YAML frontmatter delimiters.")
    else:
        try:
            end = lines.index("---", 1)
            header = "\n".join(lines[1:end])
        except ValueError:
            header = ""
            errors.append("SKILL.md frontmatter closing delimiter is missing.")
        name = re.search(r"(?m)^name:\s*([^\s#]+)\s*$", header)
        description = re.search(r"(?m)^description:\s*(.*?)\s*$", header)
        if not name or name.group(1) != root.name:
            errors.append(f"Frontmatter name must match directory name {root.name!r}.")
        elif len(name.group(1)) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name.group(1)):
            errors.append("Frontmatter name must use 1-64 lowercase letters, digits, and single hyphen separators.")
        description_text = ""
        if description:
            description_text = description.group(1).strip().strip("'\"")
            if description_text in {">", ">-", ">+", "|", "|-", "|+"}:
                field_lines = header.splitlines()
                start = next((i for i, line in enumerate(field_lines) if line.startswith("description:")), -1)
                collected = []
                for line in field_lines[start + 1:]:
                    if line and not line[0].isspace():
                        break
                    collected.append(line.strip())
                description_text = " ".join(collected).strip()
        if not description_text:
            errors.append("Frontmatter description must be present and non-empty.")
        elif len(description_text) > 1024:
            errors.append(f"Frontmatter description has {len(description_text)} characters; maximum is 1024.")

    for markdown in markdown_files(root):
        relative = markdown.relative_to(root).as_posix()
        content = FENCE_RE.sub("", markdown.read_text(encoding="utf-8"))
        for match in LINK_RE.finditer(content):
            destination = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or destination.startswith("#"):
                continue
            target_text = unquote(parsed.path)
            if not target_text:
                continue
            target = (markdown.parent / target_text).resolve()
            if not target.is_relative_to(root.resolve()):
                errors.append(f"{relative}: relative link escapes skill directory: {destination}")
            elif not target.exists():
                errors.append(f"{relative}: broken relative link: {destination}")
    for required in ("LICENSE", "NOTICE.md", "references", "scripts", "tests", "evaluations"):
        if not (root / required).exists():
            errors.append(f"Required package resource is missing: {required}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="Skill package directory (defaults to this script's package)")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    args = parser.parse_args(argv)
    errors = validate(args.root.resolve())
    result = {"tool": "technical-seo-skill-validator", "root": str(args.root.resolve()), "valid": not errors, "errors": errors}
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif errors:
        print("Invalid skill package:\n" + "\n".join(f"- {error}" for error in errors))
    else:
        print("Skill package is valid.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
