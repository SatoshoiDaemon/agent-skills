#!/usr/bin/env python3
"""Compatibility entry point for deterministic procedural sound synthesis."""

import sys
from common import finish_cli
from audio_tool import main as audio_main


if __name__ == "__main__":
    raise SystemExit(finish_cli(lambda argv: audio_main(["synthesize", *(argv or [])]), sys.argv[1:]))
