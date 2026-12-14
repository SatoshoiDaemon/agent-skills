#!/usr/bin/env python3
"""Compatibility entry point for motion audit using measured FFmpeg signals."""

import sys
from common import finish_cli
from media_tool import main as media_main


if __name__ == "__main__":
    raise SystemExit(finish_cli(lambda argv: media_main(["analyze", *(argv or [])]), sys.argv[1:]))
