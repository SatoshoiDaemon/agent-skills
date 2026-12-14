from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


validator = load_module("validate_skill", ROOT / "scripts/validate_skill.py")
manifest_builder = load_module("build_manifest", ROOT / "scripts/build_manifest.py")
inventory_builder = load_module("build_guide_inventory", ROOT / "scripts/build_guide_inventory.py")


class FrontmatterTests(unittest.TestCase):
    def test_parses_required_scalar_fields(self):
        parsed = validator.parse_frontmatter(
            "---\nname: sample-skill\ndescription: A useful skill.\n---\nBody\n"
        )
        self.assertEqual(parsed["name"], "sample-skill")
        self.assertEqual(parsed["description"], "A useful skill.")

    def test_rejects_missing_or_unclosed_frontmatter(self):
        self.assertEqual(validator.parse_frontmatter("# no metadata"), {})
        self.assertEqual(validator.parse_frontmatter("---\nname: broken"), {})

    def test_name_format_rejects_double_hyphen(self):
        self.assertIsNone(validator.NAME_RE.fullmatch("bad--name"))
        self.assertIsNotNone(validator.NAME_RE.fullmatch("good-name"))


class LinkTests(unittest.TestCase):
    def test_complete_skill_passes_structure_and_link_checks(self):
        self.assertEqual(validator.validate_skill(ROOT), [])

    def test_detects_broken_relative_markdown_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "page.md"
            page.write_text("[missing](docs/missing.md)\n", encoding="utf-8")
            errors = validator.validate_links(root, [page])
            self.assertEqual(len(errors), 1)
            self.assertIn("docs/missing.md", errors[0])

    def test_accepts_existing_and_external_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target.md"
            target.write_text("ok", encoding="utf-8")
            page = root / "page.md"
            page.write_text(
                "[local](target.md) [web](https://example.com/docs) [anchor](#top)\n",
                encoding="utf-8",
            )
            self.assertEqual(validator.validate_links(root, [page]), [])


class SnapshotTests(unittest.TestCase):
    def test_manifest_counts_match_committed_snapshot(self):
        manifest = manifest_builder.build_manifest()
        self.assertEqual(manifest["published_catalog"]["platform_features"], 280)
        self.assertEqual(manifest["published_catalog"]["feature_ids_in_readme"], 280)
        self.assertEqual(manifest["published_catalog"]["use_cases"], 210)
        self.assertEqual(manifest["published_catalog"]["use_case_ids_in_readme"], 210)
        self.assertEqual(manifest["preserved_corpus"]["raw_source_guide_markdown_files"], 256)

    def test_manifest_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "manifest.json"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/build_manifest.py"), "--output", str(output)],
                check=True,
                capture_output=True,
                text=True,
            )
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["published_catalog"]["platform_features"], 280)

    def test_guide_inventory_distinguishes_published_and_raw_guides(self):
        rows = inventory_builder.build_inventory()
        self.assertEqual(len(rows), 256)
        self.assertEqual(sum(row["status"] == "published" for row in rows), 210)
        self.assertTrue(all(row["guide_sha256"] for row in rows))


if __name__ == "__main__":
    unittest.main()

