import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
import zlib

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import build_catalog
import family_report
import search_library
import similarity_report
import svg_audit


class CatalogTests(unittest.TestCase):
    def test_builds_records_with_upstream_emoji_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            icon = root / "icon-reference/lucide/icons/heart.svg"
            icon.parent.mkdir(parents=True)
            icon.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
            icon.with_suffix(".json").write_text(json.dumps({"tags": ["love"], "categories": ["social"]}), encoding="utf-8")
            openmoji = root / "emoji-reference/openmoji/openmoji.json"
            openmoji.parent.mkdir(parents=True)
            openmoji.write_text(json.dumps([{"hexcode": "1F600", "annotation": "grinning face", "tags": "happy smile", "group": "smileys-emotion", "subgroups": "face-smiling", "emoji": "😀"}]), encoding="utf-8")
            twemoji = root / "emoji-reference/twemoji/svg/1f600.svg"
            twemoji.parent.mkdir(parents=True)
            twemoji.write_text("<svg/>", encoding="utf-8")
            rows = build_catalog.build_records(root)
        self.assertEqual(len(rows), 2)
        heart = next(row for row in rows if row["source"] == "lucide")
        self.assertIn("love", heart["tags"])
        self.assertIn("social", heart["category"])
        emoji = next(row for row in rows if row["source"] == "twemoji")
        self.assertEqual(emoji["name"], "grinning face")
        self.assertEqual(emoji["emoji"], "😀")

    def test_search_ranks_names_and_filters_metadata(self):
        rows = [
            {"name": "heart", "source": "lucide", "family": "lucide", "type": "icon", "category": "social", "tags": ["love"], "style": "outline", "license": "ISC"},
            {"name": "broken heart", "source": "openmoji", "family": "openmoji", "type": "emoji", "category": "smileys", "tags": ["love"], "style": "color", "license": "CC-BY-SA-4.0"},
            {"name": "angry face", "source": "openmoji", "family": "openmoji", "type": "emoji", "category": "smileys", "tags": ["unhappy", "angry"], "style": "color", "license": "CC-BY-SA-4.0"},
            {"name": "happy face", "source": "openmoji", "family": "openmoji", "type": "emoji", "category": "smileys", "tags": ["happy", "smile"], "style": "color", "license": "CC-BY-SA-4.0"},
        ]
        result = search_library.search_records(rows, "heart", {"type": "emoji"}, 10)
        self.assertEqual([item["name"] for item in result], ["broken heart"])
        result = search_library.search_records(rows, "love", {"source": "lucide"}, 10)
        self.assertEqual([item["name"] for item in result], ["heart"])
        result = search_library.search_records(rows, "happy", {"type": "emoji"}, 10)
        self.assertEqual([item["name"] for item in result], ["happy face"])

    def test_local_catalog_is_populated(self):
        catalog = search_library.load_records(SKILL / "library/index.json")
        self.assertGreater(len(catalog), 30000)
        self.assertTrue(any(row["source"] == "fluent" for row in catalog))
        self.assertTrue(any(row["source"] == "kenney" for row in catalog))


class QualityGateTests(unittest.TestCase):
    def test_declared_families_have_expected_members_and_valid_svgs(self):
        expected = {"functional-family": 12, "game-ability-family": 8, "expressive-emoji-family": 12}
        for family, count in expected.items():
            spec = SKILL / "assets/examples" / family / "family-spec.json"
            report = family_report.build_report(spec)
            self.assertEqual(report["summary"]["memberCount"], count)
            self.assertEqual(report["summary"]["staticErrorCount"], 0)

    def test_svg_audit_refuses_dtd_and_accepts_static_svg(self):
        with tempfile.TemporaryDirectory() as temp:
            valid = Path(temp) / "valid.svg"
            valid.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 3h18"/></svg>', encoding="utf-8")
            unsafe = Path(temp) / "unsafe.svg"
            unsafe.write_text('<!DOCTYPE svg [<!ENTITY x "bad">]><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"/>', encoding="utf-8")
            good_report = svg_audit.audit(valid)
            bad_report = svg_audit.audit(unsafe)
        self.assertEqual(good_report["status"], "ok")
        self.assertEqual(bad_report["status"], "error")

    def test_similarity_hash_uses_shape_occupancy(self):
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

        def write_png(path, shape):
            rows = []
            for y in range(64):
                row = bytearray()
                for x in range(64):
                    alpha = 255 if shape(x, y) else 0
                    row.extend((20, 60, 40, alpha))
                rows.append(b"\x00" + row)
            header = struct.pack(">IIBBBBB", 64, 64, 8, 6, 0, 0, 0)
            content = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b"")
            path.write_bytes(content)

        with tempfile.TemporaryDirectory() as temp:
            left, right = Path(temp) / "left.png", Path(temp) / "right.png"
            write_png(left, lambda x, y: 8 <= x < 20 and 8 <= y < 56)
            write_png(right, lambda x, y: 8 <= x < 56 and 8 <= y < 20)
            left_hash = similarity_report.difference_hash(left)
            self.assertEqual(left_hash, similarity_report.difference_hash(left))
            self.assertNotEqual(left_hash, similarity_report.difference_hash(right))

    def test_similarity_directory_skips_generated_preview_sheets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "symbol.svg").write_text("<svg/>", encoding="utf-8")
            (root / "previews").mkdir()
            (root / "previews/contact.svg").write_text("<svg/>", encoding="utf-8")
            self.assertEqual(similarity_report.collect([root]), [root / "symbol.svg"])

    def test_evaluation_fixtures_are_prepared_not_claimed_as_run(self):
        fixture = json.loads((SKILL / "evaluations/fixtures.json").read_text(encoding="utf-8"))
        self.assertEqual(fixture["status"], "prepared-not-executed")
        classes = {row["class"] for row in fixture["scenarios"]}
        self.assertEqual(classes, {"positive", "negative", "borderline"})
        self.assertGreaterEqual(len(fixture["scenarios"]), 15)


if __name__ == "__main__":
    unittest.main()
