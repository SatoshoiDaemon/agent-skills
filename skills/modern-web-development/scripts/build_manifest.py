#!/usr/bin/env python3
"""Build a deterministic inventory of the archived Modern Web Guidance snapshot."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_README = ROOT / "references/upstream/source-snapshot-README.md"
SOURCE_GUIDES = ROOT / "references/upstream/source-guides"
PACKAGED_GUIDES = ROOT / "references/upstream/modern-web-guidance/guides"
FEATURES_RE = re.compile(r"<strong>(\d+) modern web features</strong>")
CASES_RE = re.compile(r"<strong>(\d+) real-world developer use cases</strong>")
FEATURE_LINK_RE = re.compile(
    r"web-platform-dx\.github\.io/web-features-explorer/features/([^/)]+)"
)
CASE_LINK_RE = re.compile(
    r"GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/([^/)]+)/([^/)]+)\.md"
)


def build_manifest() -> dict[str, object]:
    readme = SOURCE_README.read_text(encoding="utf-8")
    features_match = FEATURES_RE.search(readme)
    cases_match = CASES_RE.search(readme)
    if not features_match or not cases_match:
        raise ValueError("snapshot README does not contain the published feature/use-case totals")
    feature_ids = sorted(set(FEATURE_LINK_RE.findall(readme)))

    source_guides = sorted(SOURCE_GUIDES.rglob("*"))
    source_files = [p for p in source_guides if p.is_file()]
    guide_markdown = [p for p in source_files if p.name == "guide.md"]
    categories = Counter(p.relative_to(SOURCE_GUIDES).parts[0] for p in guide_markdown)
    published_ids = sorted(set(CASE_LINK_RE.findall(readme)))
    if int(features_match.group(1)) != len(feature_ids):
        raise ValueError(
            f"README announces {features_match.group(1)} features but links {len(feature_ids)} unique IDs"
        )
    if int(cases_match.group(1)) != len(published_ids):
        raise ValueError(
            f"README announces {cases_match.group(1)} use cases but links {len(published_ids)} unique IDs"
        )
    evaluation_counts = {
        name: sum(p.name == name for p in source_files)
        for name in ("demo.html", "negative-demo.html", "expectations.md", "grader.ts")
    }
    evaluation_counts["task.md"] = sum(p.name == "task.md" for p in source_files)
    packaged_markdown = [
        p for p in PACKAGED_GUIDES.rglob("*.md") if p.is_file()
    ]
    return {
        "upstream_commits": {
            "modern-web-guidance": "583b65a74d801452949eee62242c1e432b804b1e",
            "modern-web-guidance-src": "82b84eb46b1566ff67f47a295737f2baa563aa15",
        },
        "snapshot_date": "2026-12-13",
        "published_catalog": {
            "platform_features": int(features_match.group(1)),
            "feature_ids_in_readme": len(feature_ids),
            "use_cases": int(cases_match.group(1)),
            "use_case_ids_in_readme": len(published_ids),
        },
        "preserved_corpus": {
            "packaged_skill_markdown_files": len(packaged_markdown),
            "raw_source_guide_markdown_files": len(guide_markdown),
            "raw_source_files": len(source_files),
            "raw_source_bytes": sum(p.stat().st_size for p in source_files),
            "source_guides_by_category": dict(sorted(categories.items())),
            "evaluation_fixtures": evaluation_counts,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write JSON to this path instead of the default manifest")
    args = parser.parse_args()
    manifest = build_manifest()
    output = args.output or ROOT / "references/upstream/manifest.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"{manifest['published_catalog']['platform_features']} features; "
        f"{manifest['published_catalog']['use_cases']} published use cases; "
        f"{manifest['preserved_corpus']['raw_source_guide_markdown_files']} raw source guides"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

