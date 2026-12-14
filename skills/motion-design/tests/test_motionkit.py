from __future__ import annotations
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import motionkit


class MotionkitTests(unittest.TestCase):
    def setUp(self):
        self.valid = motionkit.read_json(ROOT / "examples" / "brand-reveal.motion.json")

    def test_valid_scene_and_invalid_scene(self):
        report = motionkit.validate_scene(self.valid)
        self.assertEqual(report["status"], "ok")
        bad = motionkit.read_json(ROOT / "examples" / "invalid-timeline.motion.json")
        invalid = motionkit.validate_scene(bad)
        self.assertEqual(invalid["status"], "error")
        codes = {x["code"] for x in invalid["findings"]}
        self.assertTrue({"UNKNOWN_TARGET", "KEYFRAME_OUT_OF_RANGE", "EASING_INVALID"} <= codes)

    def test_dependency_cycle_and_duplicate_times(self):
        scene = json.loads(json.dumps(self.valid))
        scene["timeline"]["dependencies"] = [{"after": "ring-scale", "target": "wordmark-opacity"},
                                               {"after": "wordmark-opacity", "target": "ring-scale"}]
        scene["timeline"]["tracks"][0]["keyframes"][1]["time_ms"] = 0
        report = motionkit.validate_scene(scene)
        codes = {x["code"] for x in report["findings"]}
        self.assertIn("DEPENDENCY_CYCLE", codes)
        self.assertIn("KEYFRAME_ORDER", codes)

    def test_keyframe_report_and_loop_check(self):
        report = motionkit.keyframe_report(self.valid)
        self.assertEqual(report["metrics"]["track_count"], 2)
        self.assertGreater(report["metrics"]["tracks"][0]["gap_max_ms"], 0)
        scene = json.loads(json.dumps(self.valid))
        track = scene["timeline"]["tracks"][0]
        track["loop"] = {"mode": "repeat", "count": None}
        loop = motionkit.loop_report(scene)
        self.assertEqual(loop["status"], "warning")
        self.assertIn("LOOP_VALUE_SEAM", {x["code"] for x in loop["findings"]})

    def test_easing_curves_and_validation(self):
        report = motionkit.easing_report("ease-out", 101)
        points = report["metrics"]["points"]
        self.assertAlmostEqual(points[0]["value"], 0, places=7)
        self.assertAlmostEqual(points[-1]["value"], 1, places=7)
        self.assertTrue(report["metrics"]["monotonic"])
        overshoot = motionkit.easing_report("cubic-bezier", 51, (0.2, 1.4, 0.8, 1.4))
        self.assertTrue(overshoot["metrics"]["overshoots_unit_interval"])
        with self.assertRaises(ValueError):
            motionkit.easing_report("cubic-bezier", 10)

    def test_step_easing_sampling(self):
        track = {"keyframes": [{"time_ms": 0, "value": 0, "easing": "step-start"}, {"time_ms": 100, "value": 1}]}
        self.assertEqual(motionkit.sample_track(track, 1), 1)
        track["keyframes"][0]["easing"] = "step-end"
        self.assertEqual(motionkit.sample_track(track, 99), 0)

    def test_spring_simulation_reproducible(self):
        first = motionkit.spring_report(170, 22, 1, 1.2, 60, 0, 1, 0)
        second = motionkit.spring_report(170, 22, 1, 1.2, 60, 0, 1, 0)
        self.assertEqual(first, second)
        self.assertEqual(first["analysis_kind"], "simulation")
        self.assertAlmostEqual(first["metrics"]["samples"][-1]["time_s"], 1.2)
        with self.assertRaises(ValueError):
            motionkit.spring_report(170, 22, 0, 1, 60, 0, 1, 0)

    def test_tokens_and_size_estimate(self):
        tokens = motionkit.token_report("editorial", 250, "css")
        self.assertIn("--motion-transition", tokens["metrics"]["tokens"]["css"])
        self.assertEqual(tokens["analysis_kind"], "deterministic")
        size = motionkit.estimate_size(10, 8_000_000, 1920, 1080, 30)
        self.assertEqual(size["metrics"]["estimated_compressed_bytes_at_constant_bitrate"], 10_000_000)
        self.assertGreater(size["metrics"]["estimated_uncompressed_rgba_bytes"], 1_000_000_000)

    def test_storyboard_is_safe_and_sampled(self):
        scene = json.loads(json.dumps(self.valid))
        scene["elements"][1]["properties"]["text"] = "<script>alert(1)</script>"
        svg = motionkit.storyboard_svg(scene, 5)
        self.assertIn("&lt;script&gt;", svg)
        self.assertNotIn("<script>", svg)
        self.assertEqual(svg.count("Frame "), 5)

    def test_svg_and_css_audits(self):
        with tempfile.TemporaryDirectory() as temp:
            svg = pathlib.Path(temp) / "unsafe.svg"
            svg.write_text('<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg"><script/><rect onclick="x()"/><image href="https://example.test/x.png"/></svg>')
            report = motionkit.svg_audit(str(svg))
            codes = {x["code"] for x in report["findings"]}
            self.assertTrue({"SVG_DTD_ENTITY", "SVG_SCRIPT", "SVG_EVENT_HANDLER", "SVG_EXTERNAL_REFERENCE"} <= codes)
            css = pathlib.Path(temp) / "motion.css"
            css.write_text(".x{transition:width 200ms ease}@keyframes move{0%{left:0}100%{left:10px}} @media(prefers-reduced-motion: reduce){.x{animation:none}}")
            css_report = motionkit.css_audit(str(css))
            self.assertTrue(css_report["metrics"]["has_reduced_motion_rule"])
            self.assertIn("left", css_report["metrics"]["layout_properties"])

    def test_accessibility_and_family_are_explicitly_heuristic(self):
        scene = json.loads(json.dumps(self.valid))
        scene.pop("motion_variants")
        report = motionkit.accessibility_audit(scene)
        self.assertEqual(report["analysis_kind"], "heuristic")
        self.assertIn("REDUCED_VARIANT_MISSING", {x["code"] for x in report["findings"]})
        family = motionkit.family_report(motionkit.read_json(ROOT / "examples" / "brand-family.json"))
        self.assertEqual(family["analysis_kind"], "heuristic")
        self.assertEqual(family["metrics"]["members"], 4)

    def test_cli_structured_output_and_exit_codes(self):
        command = [sys.executable, str(ROOT / "scripts" / "motionkit.py"), "validate", str(ROOT / "examples" / "brand-reveal.motion.json")]
        proc = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["tool"], "validate")
        bad = [sys.executable, str(ROOT / "scripts" / "motionkit.py"), "validate", str(ROOT / "examples" / "invalid-timeline.motion.json")]
        failed = subprocess.run(bad, capture_output=True, text=True)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(json.loads(failed.stdout)["status"], "error")
        shape_bad = [sys.executable, str(ROOT / "scripts" / "motionkit.py"), "validate", str(ROOT / "examples" / "invalid-schema.motion.json")]
        shape_failed = subprocess.run(shape_bad, capture_output=True, text=True)
        self.assertEqual(shape_failed.returncode, 1)
        self.assertIn("SCENE_DIMENSION", {x["code"] for x in json.loads(shape_failed.stdout)["findings"]})


if __name__ == "__main__":
    unittest.main()
