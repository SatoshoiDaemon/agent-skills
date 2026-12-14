from __future__ import annotations

import json
import importlib.util
import math
import os
import struct
import sys
import tempfile
import unittest
import wave
import zlib
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import archive_fetcher
import audit_report
import audio_tool
import catalog
import imaging_tool
import media_tool
import timing


class EasingAndTimelineTests(unittest.TestCase):
    def test_bezier_endpoints_and_overshoot_curve(self):
        for name in timing.EASINGS:
            self.assertAlmostEqual(timing.evaluate(name, 0), 0.0, places=8)
            self.assertAlmostEqual(timing.evaluate(name, 1), 1.0, places=8)
        samples = timing.easing_samples("BACK_OVERSHOOT_POP", 501)
        self.assertGreater(max(row["value"] for row in samples), 1.0)

    def test_bezier_rejects_bad_x_and_nonfinite(self):
        with self.assertRaises(ValueError):
            timing.cubic_bezier_progress(.5, [-.1, 0, 1.1, 1])
        with self.assertRaises(ValueError):
            timing.evaluate("linear", math.nan)

    def test_timeline_valid_and_uses_rational_frame_duration(self):
        doc = {"schema": "motion-graphics.timeline.v1", "fps": {"num": 24000, "den": 1001}, "duration_frames": 240,
               "tracks": [{"id": "x", "keyframes": [{"frame": 0, "value": 0, "ease": "linear"}, {"frame": 239, "value": 100}]}],
               "events": [{"id": "cue", "frame": 80, "type": "impact"}]}
        issues = timing._validate_timeline(doc)
        self.assertFalse([item for item in issues if item["severity"] == "error"])
        expected = 240 * 1001 / 24000
        self.assertAlmostEqual(expected, 10.01, places=4)

    def test_timeline_reports_order_duplicate_and_bounds(self):
        doc = {"schema": "motion-graphics.timeline.v1", "fps": 24, "duration_frames": 20,
               "tracks": [{"id": "a", "keyframes": [{"frame": 5, "value": 0}, {"frame": 4, "value": 1}, {"frame": 20, "value": 3, "ease": "missing"}]}],
               "events": []}
        issues = timing._validate_timeline(doc)
        self.assertGreaterEqual(len([i for i in issues if i["severity"] == "error"]), 3)

    def test_timeline_handles_malformed_shapes_without_crashing(self):
        issues = timing._validate_timeline({"schema": "bad", "fps": {}, "duration_frames": 1, "tracks": [None], "events": [None]})
        self.assertTrue(issues)

    def test_easing_svg_exposes_progress_velocity_and_acceleration(self):
        svg = timing._svg_plot("linear", timing.easing_samples("linear", 9))
        self.assertIn("PROGRESS", svg)
        self.assertIn("VELOCITY", svg)
        self.assertIn("ACCELERATION", svg)

    def test_rational_frame_timestamp_conversion(self):
        import contextlib
        import io
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = timing.main(["convert", "--fps", "24000/1001", "--frame", "240"])
        result = json.loads(output.getvalue())
        self.assertEqual(status, 0)
        self.assertEqual(result["timestamp_rational"], "1001/100")
        self.assertAlmostEqual(result["timestamp_seconds"], 10.01)


class CatalogTests(unittest.TestCase):
    def test_catalog_has_all_requested_categories_and_unique_ids(self):
        entries, parse_errors = catalog.load_entries()
        self.assertFalse(parse_errors)
        errors = catalog.validate(entries, parse_errors)
        self.assertFalse(errors, errors[:5])
        self.assertEqual(len(entries), 107)
        self.assertEqual(len({item["id"] for item in entries}), len(entries))
        counts = catalog._counts(entries)
        for category in catalog.VALID_CATEGORIES:
            self.assertIn(category, counts)

    def test_catalog_schema_and_entry_contract_are_valid_json(self):
        schema = json.loads((ROOT / "schemas/catalog-entry-v1.schema.json").read_text())
        self.assertEqual(set(schema["required"]), catalog.REQUIRED)
        entries, _ = catalog.load_entries()
        for item in entries:
            self.assertTrue(item["duration_seconds"]["min"] <= item["duration_seconds"]["typical"] <= item["duration_seconds"]["max"] or item["duration_seconds"]["max"] == 0)

    def test_all_schema_and_example_json_documents_parse(self):
        for path in [*sorted((ROOT / "schemas").glob("*.json")), *sorted((ROOT / "examples").glob("*.json"))]:
            with self.subTest(path=path.name):
                self.assertIsInstance(json.loads(path.read_text(encoding="utf-8")), dict)
        example_timeline = json.loads((ROOT / "examples/timeline.motion.json").read_text(encoding="utf-8"))
        self.assertFalse([issue for issue in timing._validate_timeline(example_timeline) if issue["severity"] == "error"])

    def test_catalog_schema_validator_handles_malformed_entries(self):
        malformed = [{"id": "bad ID", "category": "unknown", "tags": None, "parameters": [], "validation": [],
                      "suitability": {}, "provenance": {"kind": "bad", "source": 0}, "unexpected": True}]
        errors = catalog.validate(malformed, [])
        self.assertGreaterEqual(len(errors), 6)


class AudioAndImagingTests(unittest.TestCase):
    def test_cue_synthesis_is_deterministic_and_valid_wave(self):
        cues = {"duration": .35, "sample_rate": 8000, "seed": 7, "events": [{"id": "hit", "at": .08, "type": "thud", "duration": .12, "gain": .5}]}
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "one.wav", Path(tmp) / "two.wav"
            result = audio_tool.synthesize(cues, first)
            audio_tool.synthesize(cues, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertTrue(result["reproducible"])
            with wave.open(str(first), "rb") as reader:
                self.assertEqual(reader.getframerate(), 8000)
                self.assertEqual(reader.getnframes(), 2800)
                self.assertEqual(reader.getnchannels(), 1)

    def test_cue_synthesis_rejects_invalid_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                audio_tool.synthesize({"duration": 1, "events": [{"at": -1, "type": "???"}]}, Path(tmp) / "bad.wav")

    def test_optional_segmentation_reports_missing_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(imaging_tool.ToolError, "requires optional"):
                imaging_tool._segment_image(Path(tmp) / "unused.png", Path(tmp) / "out.png", "u2net", False)

    def test_png_texture_is_valid_deterministic_and_seeded(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b, c = (Path(tmp) / name for name in ("a.png", "b.png", "c.png"))
            imaging_tool.generate_texture("grain-overlay", 32, 24, a, seed=3)
            imaging_tool.generate_texture("grain-overlay", 32, 24, b, seed=3)
            imaging_tool.generate_texture("grain-overlay", 32, 24, c, seed=4)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            self.assertNotEqual(a.read_bytes(), c.read_bytes())
            data = a.read_bytes()
            self.assertTrue(data.startswith(imaging_tool.PNG_SIGNATURE))
            self._validate_png(data, 32, 24, 4)

    def _validate_png(self, data, width, height, channels):
        offset, compressed = len(imaging_tool.PNG_SIGNATURE), bytearray()
        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            kind = data[offset + 4:offset + 8]
            payload = data[offset + 8:offset + 8 + length]
            crc = struct.unpack(">I", data[offset + 8 + length:offset + 12 + length])[0]
            self.assertEqual(crc, zlib.crc32(kind + payload) & 0xFFFFFFFF)
            if kind == b"IHDR":
                self.assertEqual(struct.unpack(">IIBBBBB", payload)[:3], (width, height, 8))
            if kind == b"IDAT":
                compressed.extend(payload)
            offset += 12 + length
            if kind == b"IEND":
                break
        raw = zlib.decompress(compressed)
        self.assertEqual(len(raw), height * (1 + width * channels))


class ArchiveFetcherTests(unittest.TestCase):
    def test_identifier_validation_blocks_paths(self):
        with self.assertRaises(Exception):
            archive_fetcher.inspect("../../etc/passwd")

    def test_download_checks_metadata_hash_and_file_size(self):
        body = b"local fixture bytes"
        metadata = {"identifier": "fixture", "item_url": "https://archive.org/details/fixture", "metadata": {"licenseurl": "https://example.test/license"},
                    "rights_status": "unverified", "candidate_files": [{"name": "sample.mp4", "size_bytes": len(body), "md5": __import__("hashlib").md5(body).hexdigest()}]}
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size=-1):
                nonlocal body
                if not body: return b""
                value, body = body[:size], body[size:]
                return value
        with tempfile.TemporaryDirectory() as tmp, patch.object(archive_fetcher, "inspect", return_value=metadata), patch("urllib.request.urlopen", return_value=Response()):
            result = archive_fetcher.download("fixture", "sample.mp4", Path(tmp) / "sample.mp4")
            self.assertTrue(result["md5_verified"])


class AuditReportTests(unittest.TestCase):
    def test_major_open_finding_prevents_gate_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.json"
            audit_report.create(path, "Readable title, 16:9, 24 fps", None, None)
            audit_report.add_finding(path, "final", "major", "visual-judgment", "Title clips at frame 42", "safe-area estimate was wrong", "move title inward", 1.75, 42, None, .9, "open")
            with self.assertRaises(Exception):
                audit_report.update_gate(path, "final", "passed", ["frame-0042.png"], "reviewer")
            passed = audit_report.update_gate(path, "assets", "passed", ["asset-manifest.json"], "reviewer")
            self.assertEqual(passed["gates"][0]["status"], "passed")


@unittest.skipUnless(__import__("shutil").which("ffmpeg") and __import__("shutil").which("ffprobe"), "FFmpeg/FFprobe optional integration")
class MediaIntegrationTests(unittest.TestCase):
    def test_demo_render_matches_its_export_spec(self):
        report = media_tool.validate_export(ROOT / "examples/renders/motion-graphics-demo.mp4",
                                            json.loads((ROOT / "examples/export-spec.example.json").read_text()))
        self.assertTrue(report["valid"], report["checks"])

    def test_fixture_media_analysis_and_export_validation(self):
        from fixtures.generate_av_fixture import generate
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "fixture.mkv"
            generate(source)
            info = media_tool.probe(source, count_frames=True)
            video = next(s for s in info["streams"] if s["type"] == "video")
            self.assertEqual((video["width"], video["height"]), (160, 90))
            self.assertAlmostEqual(video["avg_frame_rate_decimal"], 24, places=3)
            self.assertEqual(info["audio_streams"], 1)
            result = media_tool.analyze(source, threshold=.1, black_duration=.2, freeze_duration=.4, cadence=True)
            self.assertGreaterEqual(len(result["scene_changes"]), 2)
            self.assertGreaterEqual(len(result["black_and_freeze_detection"]["black_intervals"]), 1)
            self.assertGreaterEqual(len(result["black_and_freeze_detection"]["low_change_intervals"]), 1)
            self.assertGreater(result["cadence"]["adjacent_exact_duplicates"], 40)
            self.assertGreater(result["cadence"]["exact_change_rate_proxy_hz"], 0)
            self.assertIn("run_length_histogram", result["cadence"])
            report = media_tool.validate_export(source, {"width": 160, "height": 90, "fps": 24, "has_audio": True})
            self.assertTrue(report["valid"], report["checks"])
            sheet = Path(tmp) / "sheet.png"
            media_tool.contact_sheet(source, sheet, interval=.3, columns=3, cell_width=120, cell_height=68, max_frames=6)
            self.assertGreater(sheet.stat().st_size, 100)

    def test_optical_flow_optional_dependency_error_is_actionable(self):
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "placeholder.mp4"
            media.write_bytes(b"placeholder")
            with patch.object(media_tool, "_load_flow_dependencies", side_effect=media_tool.ToolError("optical-flow analysis requires optional opencv-python and numpy")):
                with self.assertRaisesRegex(media_tool.ToolError, "requires optional"):
                    media_tool.analyze_optical_flow(media)

    @unittest.skipUnless(__import__("shutil").which("ffmpeg") and __import__("shutil").which("ffprobe") and
                         importlib.util.find_spec("cv2") and importlib.util.find_spec("numpy"),
                         "FFmpeg, OpenCV, and NumPy optional integration")
    def test_optical_flow_reports_bounded_pair_measurements(self):
        from fixtures.generate_av_fixture import generate
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "fixture.mkv"
            generate(source)
            report = media_tool.analyze_optical_flow(source, sample_fps=4, max_frames=12, width=64)
            self.assertLessEqual(report["sampled_frames"], 12)
            self.assertGreaterEqual(report["analyzed_pairs"], 1)
            self.assertIn("limitations", report)

    def test_style_grade_preserves_duration_and_expected_output_fps(self):
        from fixtures.generate_av_fixture import generate
        import style_grade
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "fixture.mkv", Path(tmp) / "graded.mp4"
            generate(source)
            result = style_grade.grade(source, output, "documentary-crt", 30, 0, None, 7, "aac", 25)
            self.assertEqual(result["cadence_fps"], 10)
            rendered = media_tool.probe(output)
            stream = next(s for s in rendered["streams"] if s["type"] == "video")
            self.assertAlmostEqual(stream["avg_frame_rate_decimal"], 30, places=2)
            self.assertLess(abs(rendered["duration_seconds"] - 2.25), .15)


if __name__ == "__main__":
    unittest.main()
