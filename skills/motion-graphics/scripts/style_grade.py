#!/usr/bin/env python3
"""Optional FFmpeg look adapter for profile-scoped documentary analog treatments."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import ToolError, emit_json, require_program, run_checked
from media_tool import probe


LOOKS = {
    "documentary-crt": {"cadence": 10.0, "filters": ["eq=contrast=1.06:saturation=0.78:brightness=-0.012", "vignette=angle=PI/5", "drawgrid=w=iw:h=4:t=1:c=black@0.10"]},
    "parchment-scrapbook": {"cadence": 12.0, "filters": ["eq=contrast=1.03:saturation=0.70:brightness=0.005", "colorbalance=rs=0.05:gs=0.015:bs=-0.045", "vignette=angle=PI/4"]},
    "none": {"cadence": None, "filters": []},
}


def grade(input_path: Path, output_path: Path, look: str, output_fps: float, grain: float, cadence_fps: float | None, seed: int, audio_codec: str, crf: int) -> dict:
    ffmpeg = require_program("ffmpeg", "apply an optional profile-scoped grade")
    if not input_path.is_file():
        raise ToolError(f"input does not exist: {input_path}")
    if output_fps <= 0 or output_fps > 120 or grain < 0 or grain > 100 or crf < 0 or crf > 51:
        raise ToolError("output fps must be (0,120], grain 0..100, and CRF 0..51")
    cadence = cadence_fps if cadence_fps is not None else LOOKS[look]["cadence"]
    if cadence is not None and (cadence <= 0 or cadence > output_fps):
        raise ToolError("cadence fps must be positive and no greater than output fps")
    filters = list(LOOKS[look]["filters"])
    if grain:
        filters.append(f"noise=alls={grain:g}:allf=t+u:all_seed={seed}")
    # Sampling then restoring the output clock creates stable repeated frames. It is a
    # deliberate style option; other looks should generally omit cadence reduction.
    if cadence is not None:
        filters += [f"fps={cadence:g}", f"fps={output_fps:g}"]
    filters += ["format=yuv420p"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", str(input_path), "-map", "0:v:0", "-map", "0:a?", "-vf", ",".join(filters),
               "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-r", f"{output_fps:g}"]
    if audio_codec == "copy":
        command += ["-c:a", "copy"]
    else:
        command += ["-c:a", audio_codec, "-b:a", "192k"]
    command += ["-movflags", "+faststart", str(output_path)]
    run_checked(command, purpose=f"render {look} grade")
    result = probe(output_path)
    return {"input": str(input_path), "output": str(output_path), "look": look, "filters": filters, "output_fps": output_fps,
            "cadence_fps": cadence, "grain": grain, "seed": seed, "render_probe": result,
            "profile_scope": "These recipes are documentary-collage options, not a general motion-graphics default.",
            "limitations": ["FFmpeg filter availability varies by build", "the result is a new lossy video render", "per-frame grade and audio metadata are not preserved", "validate cadence and audio sync on the rendered file"]}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Apply a profile-scoped analog look through FFmpeg")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--look", choices=sorted(LOOKS), default="documentary-crt")
    parser.add_argument("--output-fps", type=float, default=30)
    parser.add_argument("--cadence-fps", type=float, help="override profile cadence; use with intent, not as a global rule")
    parser.add_argument("--grain", type=float, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--audio-codec", choices=["aac", "libopus", "copy"], default="aac")
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--out")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    emit_json(grade(Path(args.input), Path(args.output), args.look, args.output_fps, args.grain, args.cadence_fps, args.seed, args.audio_codec, args.crf), args.out)
    return 0


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
