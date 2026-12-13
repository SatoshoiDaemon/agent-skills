#!/usr/bin/env python3
"""Validate Agent Skills metadata and authored local Markdown references."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
PLACEHOLDER_RE = re.compile(r"(?im)\b(?:TODO|TBD|FIXME)\b|<placeholder>", re.I)
REQUIRED = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "NOTICE.md",
    "CHANGELOG.md",
    "references/sources.md",
    "references/capability-matrix.md",
    "references/compatibility.md",
    "references/modernization.md",
    "evaluations/README.md",
    "evaluations/ab-methodology.md",
    "scripts/build_manifest.py",
    "scripts/build_guide_inventory.py",
    "scripts/validate_skill.py",
    "tests/test_scripts.py",
)
WORKFLOWS = (
    "feature-development.md",
    "component-implementation.md",
    "legacy-modernization.md",
    "compatibility-audit.md",
    "accessibility-audit.md",
    "performance-diagnosis.md",
    "code-review.md",
    "api-dependency-selection.md",
    "regression-investigation.md",
    "architecture-planning.md",
)
EVALUATION_CASES = tuple(f"{number:02d}-" for number in range(1, 19))


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}
    values: dict[str, str] = {}
    for line in lines[1:end]:
        if not line or line[0].isspace() or line.lstrip().startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip("'\"")
    return values


def authored_markdown(root: Path) -> list[Path]:
    return [
        path for path in root.rglob("*.md")
        if "upstream" not in path.relative_to(root).parts
    ]


def validate_links(root: Path, markdown_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for file_path in markdown_files:
        text = file_path.read_text(encoding="utf-8")
        for raw_target in LINK_RE.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            relative = Path(unquote(parsed.path))
            destination = (file_path.parent / relative).resolve()
            if not destination.exists():
                errors.append(
                    f"{file_path.relative_to(root)}: broken local link {raw_target}"
                )
    return errors


def validate_skill(root: Path) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    for relative in REQUIRED:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")
    workflow_dir = root / "references/workflows"
    workflow_files = sorted(workflow_dir.glob("*.md")) if workflow_dir.is_dir() else []
    actual_workflows = {path.name for path in workflow_files}
    if actual_workflows != set(WORKFLOWS):
        errors.append(
            "workflow inventory mismatch: "
            f"expected {len(WORKFLOWS)}, found {len(actual_workflows)}"
        )
    case_dir = root / "evaluations/cases"
    case_files = sorted(case_dir.glob("*.md")) if case_dir.is_dir() else []
    if len(case_files) != len(EVALUATION_CASES) or any(
        not any(path.name.startswith(prefix) for path in case_files)
        for prefix in EVALUATION_CASES
    ):
        errors.append(
            f"evaluation inventory mismatch: expected 18 cases, found {len(case_files)}"
        )

    skill_path = root / "SKILL.md"
    if not skill_path.is_file():
        return errors
    text = skill_path.read_text(encoding="utf-8")
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md exceeds the 500-line recommendation")
    metadata = parse_frontmatter(text)
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if not metadata:
        errors.append("SKILL.md must begin with valid YAML frontmatter")
    if not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append("frontmatter name must be lowercase, hyphenated, and at most 64 characters")
    if name != root.name:
        errors.append(f"frontmatter name {name!r} must match directory {root.name!r}")
    if not description or len(description) > 1024:
        errors.append("frontmatter description must contain 1–1024 characters")

    markdown_files = authored_markdown(root)
    errors.extend(validate_links(root, markdown_files))
    for file_path in markdown_files:
        if PLACEHOLDER_RE.search(file_path.read_text(encoding="utf-8")):
            errors.append(f"unfinished placeholder in {file_path.relative_to(root)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", nargs="?", default=".", help="skill directory")
    args = parser.parse_args()
    errors = validate_skill(Path(args.skill_dir))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {Path(args.skill_dir).resolve()} satisfies the structural checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

