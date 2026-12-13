import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "scripts" / "svg_audit.py"
FAMILY = ROOT / "scripts" / "family_report.py"
RENDER = ROOT / "scripts" / "render_previews.py"
EXAMPLE = ROOT / "assets" / "examples" / "orbit-rank"


class SvgToolTests(unittest.TestCase):
    def test_audit_marks_malformed_svg_as_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "broken.svg"
            source.write_text("<svg><path></svg", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(AUDIT), str(source), "--json"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)[0]
        self.assertEqual(report["status"], "error")
        self.assertIn("unreadable-svg", {item["code"] for item in report["findings"]})

    def test_audit_flags_active_svg_content(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "active.svg"
            source.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
                '<script>alert(1)</script><rect width="10" height="10" onclick="run()"/>'
                "</svg>",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(AUDIT), str(source), "--json"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)[0]
        self.assertEqual(report["status"], "error")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("script-element", codes)
        self.assertIn("event-handler", codes)

    def test_family_report_reads_all_original_example_members(self):
        result = subprocess.run(
            [sys.executable, str(FAMILY), str(EXAMPLE / "family-spec.json"), "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["summary"]["memberCount"], 3)
        self.assertEqual(report["summary"]["staticErrorCount"], 0)

    @unittest.skipUnless(shutil.which("rsvg-convert"), "rsvg-convert is not installed")
    def test_renderer_outputs_square_assets_and_proportional_sheet(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result = subprocess.run(
                [
                    sys.executable,
                    str(RENDER),
                    str(EXAMPLE / "rank-copper.svg"),
                    "--sizes",
                    "64",
                    "--backgrounds",
                    "#ffffff",
                    "#17212b",
                    "--renderer",
                    "rsvg-convert",
                    "--out-dir",
                    temp_dir,
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            square = Path(temp_dir) / "01-rank-copper-64px.png"
            sheet = Path(temp_dir) / "comparison-sheet.png"
            self.assertTrue(square.is_file())
            self.assertTrue(sheet.is_file())
            self.assertEqual(self.png_dimensions(square), (64, 64))
            self.assertEqual(self.png_dimensions(sheet), (548, 328))

    @staticmethod
    def png_dimensions(path):
        with path.open("rb") as stream:
            header = stream.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n":
            raise AssertionError(f"not a PNG: {path}")
        return struct.unpack(">II", header[16:24])


if __name__ == "__main__":
    unittest.main()
