#!/usr/bin/env python3
"""Local motion-graphics toolkit. Python standard library is the only base dependency."""

from __future__ import annotations

import argparse
import json
import shutil
import sys

import audio_tool
import archive_fetcher
import audit_report
import catalog
import imaging_tool
import media_tool
import style_grade
import timing
from common import ROOT, emit_json, optional_module


def _capabilities(args: argparse.Namespace) -> int:
    programs = ["ffmpeg", "ffprobe", "blender", "node", "npm", "rsvg-convert", "magick", "convert"]
    report = {
        "python": {"available": True, "version": sys.version.split()[0]},
        "programs": {name: {"available": bool(shutil.which(name)), "path": shutil.which(name)} for name in programs},
        "python_modules": {name: optional_module(name) for name in ["PIL", "numpy", "cv2", "rembg", "onnxruntime", "scenedetect", "jsonschema"]},
        "core_dependency_policy": "Python standard library only; media codecs, image backends, models, DCCs, and frameworks are optional",
        "integrations": json.loads((ROOT / "adapters" / "status.json").read_text(encoding="utf-8")),
    }
    emit_json(report, args.out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mg.py", description="Offline-first motion graphics production, analysis, and QC tools")
    subs = parser.add_subparsers(dest="group", required=True)
    capabilities = subs.add_parser("capabilities", help="discover optional executables, modules, and implemented adapters")
    capabilities.add_argument("--out")
    capabilities.set_defaults(handler=_capabilities)
    for module, name in [(catalog, "catalog"), (timing, "timing"), (media_tool, "media"), (audio_tool, "audio"), (imaging_tool, "imaging"), (archive_fetcher, "archive"), (style_grade, "style-grade")]:
        subs.add_parser(name, add_help=False)
    subs.add_parser("audit", add_help=False)
    subs.add_parser("render", add_help=False)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args, remaining = parser.parse_known_args(argv)
    if args.group in {"catalog", "timing", "media", "audio", "imaging", "archive", "style-grade"}:
        module = {"catalog": catalog, "timing": timing, "media": media_tool, "audio": audio_tool, "imaging": imaging_tool, "archive": archive_fetcher, "style-grade": style_grade}[args.group]
        return module.main(remaining)
    if args.group == "audit":
        return audit_report.main(remaining)
    if args.group == "render":
        return media_tool.main(["validate", *remaining])
    return args.handler(args)


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
