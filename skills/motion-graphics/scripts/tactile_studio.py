#!/usr/bin/env python3
"""Compatibility entry point for local procedural paper and contact-sheet assets."""

import sys
from common import finish_cli
from imaging_tool import main as imaging_main


if __name__ == "__main__":
    raise SystemExit(finish_cli(lambda argv: imaging_main(argv or []), sys.argv[1:]))
