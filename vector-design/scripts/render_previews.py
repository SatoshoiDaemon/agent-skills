#!/usr/bin/env python3
"""Render audited SVGs at chosen sizes and build a background comparison sheet."""

import argparse
import base64
import html
import importlib.util
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_audit

SVG_NS = "http://www.w3.org/2000/svg"
HEX_COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
MAX_SIZE = 8192


def available_renderers():
    found = []
    for name in ("resvg", "rsvg-convert", "inkscape"):
        if shutil.which(name):
            found.append(name)
    if importlib.util.find_spec("cairosvg"):
        found.append("cairosvg")
    return found


def render_file(renderer, source, output, width, height=None):
    expected_width = int(width)
    expected_height = int(height or width)
    if renderer == "rsvg-convert":
        command = [renderer, "--format", "png", "--width", str(expected_width), "--height", str(expected_height), "--keep-aspect-ratio", "--output", output, source]
        subprocess.run(command, check=True, capture_output=True, timeout=60)
    elif renderer == "resvg":
        command = [renderer, source, output, "--width", str(expected_width), "--height", str(expected_height)]
        subprocess.run(command, check=True, capture_output=True, timeout=60)
    elif renderer == "inkscape":
        command = [renderer, source, "--export-type=png", f"--export-filename={output}", f"--export-width={expected_width}", f"--export-height={expected_height}"]
        subprocess.run(command, check=True, capture_output=True, timeout=60)
    elif renderer == "cairosvg":
        import cairosvg
        cairosvg.svg2png(url=source, write_to=output, output_width=expected_width, output_height=expected_height)
    else:
        raise ValueError(f"Unknown renderer {renderer!r}")
    with open(output, "rb") as stream:
        header = stream.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("renderer did not produce a PNG")
    width, height = struct.unpack(">II", header[16:24])
    expected = (expected_width, expected_height)
    if (width, height) != expected:
        raise RuntimeError(f"renderer produced {width}x{height}, expected {expected[0]}x{expected[1]}")


def safe_stem(path, index):
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", stem).strip("-") or "asset"
    return f"{index:02d}-{stem}"


def make_sheet(records, backgrounds, title):
    cell_w, cell_h, margin = 250, 210, 24
    width = margin * 2 + len(backgrounds) * cell_w
    height = margin * 2 + len(records) * cell_h + 70
    checker = (f'<pattern id="checker" width="16" height="16" patternUnits="userSpaceOnUse">'
               f'<rect width="16" height="16" fill="#ffffff"/><path d="M0 0h8v8H0zm8 8h8v8H8z" fill="#dedede"/></pattern>')
    parts = [f'<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="sheet-title">',
             f'<title id="sheet-title">{html.escape(title)}</title><defs>{checker}</defs>',
             f'<rect width="100%" height="100%" fill="#f5f5f2"/>',
             f'<text x="{margin}" y="40" font-family="sans-serif" font-size="24" font-weight="700" fill="#20242b">{html.escape(title)}</text>']
    for row, record in enumerate(records):
        y = margin + 56 + row * cell_h
        try:
            with open(record["png"], "rb") as stream:
                data = base64.b64encode(stream.read()).decode("ascii")
        except OSError as exc:
            raise RuntimeError(f"could not read preview {record['png']}: {exc}") from exc
        uri = f"data:image/png;base64,{data}"
        for col, bg in enumerate(backgrounds):
            x = margin + col * cell_w
            fill = "url(#checker)" if bg == "transparent" else bg
            parts.append(f'<rect x="{x}" y="{y}" width="{cell_w-10}" height="{cell_h-12}" rx="8" fill="{fill}" stroke="#c9c9c4"/>')
            parts.append(f'<image href="{uri}" x="{x+30}" y="{y+8}" width="{cell_w-70}" height="{cell_h-82}" preserveAspectRatio="xMidYMid meet"/>')
            parts.append(f'<rect x="{x+1}" y="{y+cell_h-61}" width="{cell_w-12}" height="48" rx="4" fill="#f5f5f2"/>')
            label = f"{record['label']} · {record['size']} px"
            parts.append(f'<text x="{x+12}" y="{y+cell_h-44}" font-family="sans-serif" font-size="13" fill="#20242b">{html.escape(label)}</text>')
            parts.append(f'<text x="{x+12}" y="{y+cell_h-25}" font-family="sans-serif" font-size="12" fill="#555a60">Fundo: {html.escape(bg)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="SVG files to render")
    parser.add_argument("--sizes", nargs="+", type=int, default=[48, 128, 512], help="square output sizes in pixels")
    parser.add_argument("--backgrounds", nargs="+", default=["transparent", "#ffffff", "#17212b"], help="sheet backgrounds: transparent or hex colors")
    parser.add_argument("--out-dir", default="vector-previews", help="output directory")
    parser.add_argument("--renderer", choices=("auto", "resvg", "rsvg-convert", "inkscape", "cairosvg"), default="auto")
    parser.add_argument("--no-sheet-png", action="store_true", help="write the SVG comparison sheet but do not rasterize the sheet")
    args = parser.parse_args(argv)

    if any(size < 1 or size > MAX_SIZE for size in args.sizes):
        parser.error(f"sizes must be between 1 and {MAX_SIZE}")
    if not args.backgrounds or any(bg != "transparent" and not HEX_COLOR.fullmatch(bg) for bg in args.backgrounds):
        parser.error("backgrounds must be 'transparent' or CSS hex colors (#RGB, #RGBA, #RRGGBB, #RRGGBBAA)")
    renderers = available_renderers()
    renderer = renderers[0] if args.renderer == "auto" and renderers else args.renderer
    if args.renderer == "auto" and not renderer:
        print("No renderer found. Install resvg, librsvg (rsvg-convert), Inkscape, or CairoSVG.", file=sys.stderr)
        return 2
    if args.renderer != "auto" and args.renderer not in renderers:
        print(f"Renderer {args.renderer!r} is not available. Found: {', '.join(renderers) or 'none'}.", file=sys.stderr)
        return 2

    os.makedirs(args.out_dir, exist_ok=True)
    records = []
    errors = 0
    with tempfile.TemporaryDirectory(prefix="vector-preview-") as tmp:
        for index, source in enumerate(args.files, 1):
            report = svg_audit.audit(source)
            unsafe = [finding for finding in report["findings"] if finding["severity"] == "error"]
            if report.get("status") == "error" or unsafe:
                errors += 1
                print(f"Refusing to render {source}: static audit found an error.", file=sys.stderr)
                for finding in unsafe:
                    print(f"  [{finding['code']}] {finding['message']}", file=sys.stderr)
                continue
            stem = safe_stem(source, index)
            for size in args.sizes:
                output = os.path.abspath(os.path.join(args.out_dir, f"{stem}-{size}px.png"))
                try:
                    render_file(renderer, os.path.abspath(source), output, size)
                    records.append({"png": output, "label": os.path.basename(source), "size": size})
                    print(f"Rendered {output} ({size}x{size}, {renderer})")
                except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as exc:
                    errors += 1
                    print(f"Could not render {source} at {size}px with {renderer}: {exc}", file=sys.stderr)

        if records:
            sheet_svg = os.path.abspath(os.path.join(args.out_dir, "comparison-sheet.svg"))
            sheet_png = os.path.abspath(os.path.join(args.out_dir, "comparison-sheet.png"))
            markup = make_sheet(records, args.backgrounds, "SVG preview comparison")
            with open(sheet_svg, "w", encoding="utf-8") as stream:
                stream.write(markup)
            print(f"Wrote {sheet_svg} ({len(records)} renderings over {len(args.backgrounds)} backgrounds)")
            if not args.no_sheet_png:
                try:
                    sheet_width = 48 + len(args.backgrounds) * 250
                    sheet_height = 118 + len(records) * 210
                    render_file(renderer, sheet_svg, sheet_png, sheet_width, sheet_height)
                    print(f"Wrote {sheet_png} ({renderer})")
                except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as exc:
                    errors += 1
                    print(f"Could not rasterize comparison sheet: {exc}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
