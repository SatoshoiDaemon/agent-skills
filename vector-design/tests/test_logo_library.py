import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "library" / "logo-reference"
SEARCH = ROOT / "scripts" / "search_library.py"


class LogoReferenceLibraryTests(unittest.TestCase):
    def test_all_catalog_entries_have_local_svg_files(self):
        catalog = json.loads((LIBRARY / "catalog.json").read_text(encoding="utf-8"))
        classifications = json.loads((LIBRARY / "classifications.json").read_text(encoding="utf-8"))
        svg_files = list((LIBRARY / "svg").glob("*.svg"))

        self.assertEqual(len(catalog), 1432)
        self.assertEqual(len(classifications), 1432)
        self.assertEqual(len(svg_files), 1432)
        self.assertEqual({row["file"] for row in catalog}, {row["file"] for row in classifications})
        self.assertTrue(all((LIBRARY / "svg" / row["file"]).is_file() for row in catalog))

    def test_search_summary_uses_full_catalog(self):
        result = subprocess.run(
            [sys.executable, str(SEARCH), "--summary"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("1432 logos match (of 1432)", result.stdout)

    def test_search_json_keeps_upstream_classification_fields(self):
        result = subprocess.run(
            [sys.executable, str(SEARCH), "--exemplary", "--limit", "1", "--format", "json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        rows = json.loads(result.stdout)
        self.assertEqual(len(rows), 1)
        self.assertTrue({"file", "mark_type", "techniques", "geometry", "industry", "subject"}.issubset(rows[0]))

    def test_search_paths_resolve_to_local_references(self):
        result = subprocess.run(
            [sys.executable, str(SEARCH), "--type", "emblem", "--limit", "3", "--format", "paths"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        paths = [Path(line) for line in result.stdout.splitlines() if line.strip()]
        self.assertTrue(paths)
        self.assertLessEqual(len(paths), 3)
        self.assertTrue(all(path.is_file() for path in paths))

    def test_original_trademark_notice_is_present_and_separate(self):
        notice = (LIBRARY / "UPSTREAM-TRADEMARKS.md").read_text(encoding="utf-8")
        self.assertIn("does **not** apply to these files", notice)
        self.assertIn("never to copy, trace or imitate", notice)

    def test_original_gallery_keeps_offline_data_and_relative_svg_paths(self):
        gallery = (LIBRARY / "gallery.html").read_text(encoding="utf-8")
        self.assertEqual(gallery.count('"file":'), 1432)
        self.assertIn('src="svg/${d.file}"', gallery)
        self.assertNotIn("fetch(", gallery)


if __name__ == "__main__":
    unittest.main()
