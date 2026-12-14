#!/usr/bin/env python3
"""Generate a tiny FFV1/PCM clip with known cuts, a black interval, and still holds."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def generate(output: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg is required to generate this optional integration fixture")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [ffmpeg, "-y", "-hide_banner", "-v", "error",
               "-f", "lavfi", "-i", "color=c=red:s=160x90:r=24:d=0.75",
               "-f", "lavfi", "-i", "color=c=black:s=160x90:r=24:d=0.75",
               "-f", "lavfi", "-i", "color=c=blue:s=160x90:r=24:d=0.75",
               "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2.25",
               "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
               "-map", "[v]", "-map", "3:a:0", "-c:v", "ffv1", "-level", "3", "-c:a", "pcm_s16le", "-fflags", "+bitexact", str(output)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    generate(parser.parse_args().output)
