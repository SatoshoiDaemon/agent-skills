#!/usr/bin/env python3
"""Rank approximate SVG shape similarities with a small alpha-mask difference hash."""

import argparse
import itertools
import json
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_previews
import svg_audit

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
    return a if pa <= pb and pa <= pc else b if pb <= pc else c


def png_alpha(path):
    raw = Path(path).read_bytes()
    if not raw.startswith(PNG_SIGNATURE):
        raise ValueError(f"not a PNG: {path}")
    offset, chunks, width, height, bit_depth, color_type, interlace = 8, [], None, None, None, None, None
    while offset + 12 <= len(raw):
        length = struct.unpack(">I", raw[offset:offset+4])[0]
        kind = raw[offset+4:offset+8]
        data = raw[offset+8:offset+8+length]
        offset += length + 12
        if kind == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", data)
        elif kind == b"IDAT":
            chunks.append(data)
        elif kind == b"IEND":
            break
    if bit_depth != 8 or interlace != 0 or color_type not in (0, 2, 4, 6):
        raise ValueError("hash input must be non-interlaced 8-bit grayscale, RGB, grayscale-alpha, or RGBA PNG")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    row_bytes = width * channels
    decoded = zlib.decompress(b"".join(chunks))
    rows, prior, cursor = [], bytearray(row_bytes), 0
    for _ in range(height):
        filter_type = decoded[cursor]
        cursor += 1
        scan = bytearray(decoded[cursor:cursor+row_bytes])
        cursor += row_bytes
        for x in range(row_bytes):
            left = scan[x-channels] if x >= channels else 0
            up = prior[x]
            upper_left = prior[x-channels] if x >= channels else 0
            if filter_type == 1:
                scan[x] = (scan[x] + left) & 255
            elif filter_type == 2:
                scan[x] = (scan[x] + up) & 255
            elif filter_type == 3:
                scan[x] = (scan[x] + ((left + up) // 2)) & 255
            elif filter_type == 4:
                scan[x] = (scan[x] + paeth(left, up, upper_left)) & 255
            elif filter_type != 0:
                raise ValueError(f"unsupported PNG filter {filter_type}")
        rows.append(scan)
        prior = scan
    alpha = []
    for row in rows:
        values = []
        for x in range(width):
            if color_type == 6:
                values.append(row[x*4+3])
            elif color_type == 4:
                values.append(row[x*2+1])
            else:
                values.append(255)
        alpha.append(values)
    return width, height, alpha


def difference_hash(path):
    width, height, alpha = png_alpha(path)
    # Occupancy, not hue, is sampled. Resize by box averaging to reduce antialias noise.
    grid = []
    for gy in range(8):
        row = []
        y0, y1 = gy * height / 8, (gy + 1) * height / 8
        for gx in range(9):
            x0, x1 = gx * width / 9, (gx + 1) * width / 9
            total = count = 0
            for y in range(int(y0), min(height, max(int(y0)+1, int(y1)))):
                for x in range(int(x0), min(width, max(int(x0)+1, int(x1)))):
                    total += alpha[y][x]
                    count += 1
            row.append(total / max(count, 1))
        grid.append(row)
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | int(grid[y][x] > grid[y][x+1])
    return bits


def collect(paths):
    files = []
    for item in paths:
        path = Path(item)
        if path.is_dir():
            files.extend(candidate for candidate in path.rglob("*.svg")
                         if not any(part in {"previews", ".git", "node_modules"} for part in candidate.relative_to(path).parts))
        elif path.suffix.lower() == ".svg":
            files.append(path)
        else:
            raise ValueError(f"expected an SVG file or directory of SVGs: {path}")
    return sorted({path.resolve() for path in files})


def analyze(paths, renderer="auto", max_icons=200):
    files = collect(paths)
    if not files:
        raise ValueError("no SVG inputs found")
    if len(files) > max_icons:
        raise ValueError(f"refusing a quadratic comparison of {len(files)} files; limit is {max_icons}")
    choices = render_previews.available_renderers()
    renderer = choices[0] if renderer == "auto" and choices else renderer
    if renderer not in choices:
        raise RuntimeError("No supported SVG renderer found")
    hashes = {}
    with tempfile.TemporaryDirectory(prefix="icon-shape-hash-") as temp:
        for i, path in enumerate(files):
            audit = svg_audit.audit(path)
            if audit.get("status") == "error":
                raise ValueError(f"unsafe or malformed SVG refused: {path} ({audit['findings']})")
            output = Path(temp) / f"{i}.png"
            render_previews.render_file(renderer, str(path), str(output), 64)
            hashes[path] = difference_hash(output)
    rows = []
    for left, right in itertools.combinations(files, 2):
        distance = (hashes[left] ^ hashes[right]).bit_count()
        similarity = 1 - distance / 64
        rows.append({"left": str(left), "right": str(right), "similarity": round(similarity, 4), "hammingDistance": distance})
    return sorted(rows, key=lambda row: (-row["similarity"], row["left"], row["right"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", help="SVG paths or directories (at most 200 SVGs)")
    parser.add_argument("--threshold", type=float, default=0.75, help="minimum shape-hash similarity to show (0..1)")
    parser.add_argument("--max-icons", type=int, default=200)
    parser.add_argument("--renderer", default="auto", choices=("auto", "rsvg-convert", "resvg", "inkscape", "cairosvg"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if not 0 <= args.threshold <= 1:
        parser.error("--threshold must be between 0 and 1")
    try:
        rows = [row for row in analyze(args.inputs, args.renderer, args.max_icons) if row["similarity"] >= args.threshold]
        if args.json:
            print(json.dumps({"method": "64-bit alpha-mask difference hash", "pairs": rows, "interpretation": "Candidate ranking only; geometric similarity does not establish semantic equivalence or perceptual confusion."}, indent=2))
        else:
            for row in rows:
                print(f'{row["similarity"]:.1%}  {row["left"]}  <->  {row["right"]}')
            print(f"{len(rows)} candidate pair(s) >= {args.threshold:.0%}; visual and semantic review remains necessary.")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, zlib.error) as exc:
        print(f"Similarity analysis failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
