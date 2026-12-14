from __future__ import annotations
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import search_library


class LibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "assets" / "library" / "index.json").read_text(encoding="utf-8"))

    def test_unique_ids_and_reference_metadata(self):
        entries = self.data["entries"]
        self.assertEqual(len({entry["id"] for entry in entries}), len(entries))
        for entry in entries:
            for key in ("category", "description", "techniques", "source", "license", "license_status", "format", "context"):
                self.assertIn(key, entry, f"{entry.get('id')} missing {key}")

    def test_combined_local_search_filters(self):
        matches = search_library.search(self.data["entries"], category="transitions", technique="shared", property_name="transform")
        self.assertEqual([x["id"] for x in matches], ["view-transition-api"])
        original = search_library.search(self.data["entries"], visual="identity")
        self.assertTrue(any(x["id"] == "original-brand-reveal" for x in original))


if __name__ == "__main__":
    unittest.main()
