#!/usr/bin/env python3
"""Render a small, deterministic SVG-frame motion study and a synced synthetic cue."""

from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audio_tool import synthesize
from common import ToolError, require_program, run_checked
from media_tool import contact_sheet, probe
from timing import evaluate


WIDTH, HEIGHT, FPS, FRAMES = 640, 360, 24, 96


def make_svg(frame: int) -> str:
    progress = min(1.0, frame / 20)
    x = -220 + 220 * evaluate("EXPO_OUT_SNAP", progress)
    settle = max(0.0, 1 - abs(frame - 25) / 12)
    scale = 1 + 0.035 * settle
    stroke_progress = max(0.0, min(1.0, (frame - 20) / 28))
    stroke_offset = 250 * (1 - stroke_progress)
    label = html.escape("MOTION / SYSTEM")
    subtitle = html.escape("Frame-indexed · deterministic · tool-agnostic")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<rect width="640" height="360" fill="#111820"/>
<g stroke="#ffffff" stroke-opacity=".055" stroke-width="1">{''.join(f'<path d="M{x} 0V360"/>' for x in range(32, WIDTH, 32))}{''.join(f'<path d="M0 {y}H640"/>' for y in range(32, HEIGHT, 32))}</g>
<circle cx="518" cy="180" r="106" fill="none" stroke="#263b4b" stroke-width="1"/>
<circle cx="518" cy="180" r="72" fill="none" stroke="#263b4b" stroke-width="1"/>
<path d="M425 180H611M518 87V273" stroke="#263b4b" stroke-width="1"/>
<text x="52" y="72" font-family="sans-serif" font-size="17" letter-spacing="4" fill="#a7b9c5">MOTION GRAPHICS / STUDY 01</text>
<text x="52" y="305" font-family="sans-serif" font-size="13" letter-spacing="1.5" fill="#91a4b3">{subtitle}</text>
<g transform="translate({x:.3f} 0) scale({scale:.4f} 1)" transform-origin="210px 182px">
  <rect x="42" y="118" width="320" height="128" rx="5" fill="#38bdf8"/>
  <rect x="54" y="130" width="296" height="104" rx="2" fill="#173247"/>
  <text x="76" y="177" font-family="sans-serif" font-weight="700" font-size="31" letter-spacing="1.3" fill="#f8fafc">{label}</text>
  <text x="78" y="207" font-family="sans-serif" font-size="13" letter-spacing="1.5" fill="#9bdcf7">INTENT → TIMING → FRAME</text>
</g>
<path d="M62 274 C120 249 167 282 230 260" fill="none" stroke="#f59e0b" stroke-width="3" stroke-linecap="round" stroke-dasharray="250" stroke-dashoffset="{stroke_offset:.2f}"/>
<circle cx="230" cy="260" r="4" fill="#f59e0b" opacity="{stroke_progress:.3f}"/>
<text x="52" y="338" font-family="sans-serif" font-size="10" fill="#607484">FRAME {frame:03d} / {FRAMES - 1:03d} · {frame / FPS:.3f}s</text>
</svg>'''


def render(output: Path) -> dict:
    rsvg = require_program("rsvg-convert", "rasterize the SVG frame sequence in this demonstration")
    ffmpeg = require_program("ffmpeg", "encode the demonstration video")
    require_program("ffprobe", "inspect the demonstration render")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="motion-graphics-demo-") as tmp_name:
        temp = Path(tmp_name)
        for frame in range(FRAMES):
            svg = temp / f"frame_{frame:04d}.svg"
            png = temp / f"frame_{frame:04d}.png"
            svg.write_text(make_svg(frame), encoding="utf-8")
            run_checked([rsvg, "--format", "png", "--output", str(png), str(svg)], purpose=f"rasterize demo frame {frame}")
        cue_path = temp / "cue.wav"
        synthesize({"duration": FRAMES / FPS, "sample_rate": 48000, "seed": 4021,
                    "events": [{"id": "arrival", "at": 20 / FPS, "type": "pop", "duration": .12, "gain": .25, "frequency_hz": 420}]}, cue_path)
        run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-framerate", str(FPS), "-i", str(temp / "frame_%04d.png"), "-i", str(cue_path),
                     "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                     "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(output)], purpose="encode the motion-graphics demo")
    media = probe(output)
    sheet_path = output.with_name("motion-graphics-demo-contact.png")
    contact_sheet(output, sheet_path, interval=0.5, columns=4, cell_width=320, cell_height=180, max_frames=8)
    report = {"output": str(output), "contact_sheet": str(sheet_path), "media": media,
              "source": "procedurally authored SVG frames and seeded synthetic audio; no external images or fonts embedded",
              "timeline": {"fps": FPS, "frames": FRAMES, "duration_seconds": FRAMES / FPS, "easing": "EXPO_OUT_SNAP", "motion_model": "function of frame index"}}
    output.with_suffix(".json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "renders" / "motion-graphics-demo.mp4")
    args = parser.parse_args()
    print(json.dumps(render(args.output), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ToolError as exc:
        raise SystemExit(f"error: {exc}") from exc
