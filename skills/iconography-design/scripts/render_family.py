#!/usr/bin/env python3
"""Render a declared icon family at practical sizes and in a simple UI context."""

import argparse
import base64
import html
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import family_report
import render_previews
import svg_audit


def data_uri(path):
    raw = Path(path).read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def image_tag(path, x, y, size):
    return f'<image href="{data_uri(path)}" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid meet"/>'


def context_svg(family, names, images, dark_images=None):
    labels = [html.escape(name.replace("-", " ").title()) for name in names]
    if family == "functional-family":
        width, height = 1040, 320
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                 '<rect width="100%" height="100%" rx="24" fill="#EEF2EF"/><rect x="24" y="24" width="992" height="272" rx="16" fill="#FFFFFF" stroke="#D9E1DC"/>',
                 '<text x="48" y="53" font-family="sans-serif" font-size="16" fill="#40554A">Toolbar · 24 px assets / 48 px targets · light and dark</text>']
        for i, (label, image) in enumerate(zip(labels, images)):
            x = 42 + i * 80
            parts.append(f'<rect x="{x+8}" y="70" width="48" height="48" rx="12" fill="{("#E3F1E9" if i == 1 else "#FFFFFF")}" stroke="#D4DED7"/>')
            parts.append(image_tag(image, x + 20, 82, 24))
            parts.append(f'<text x="{x+32}" y="151" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#52665A">{label}</text>')
            if dark_images:
                parts.append(f'<rect x="{x+8}" y="177" width="48" height="48" rx="12" fill="#293A32" stroke="#587065"/>')
                parts.append(image_tag(dark_images[i], x + 20, 189, 24))
                parts.append(f'<text x="{x+32}" y="245" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#52665A">{label}</text>')
        parts.append('</svg>')
        return "".join(parts)
    if family == "game-ability-family":
        width, height = 1040, 330
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
                 '<rect width="100%" height="100%" rx="22" fill="#18202C"/><text x="42" y="52" font-family="sans-serif" font-size="17" fill="#DDE5EC">MYTHIC GROVE  ·  ABILITY BAR  ·  64 px symbols</text>',
                 '<rect x="30" y="78" width="980" height="210" rx="22" fill="#252F3D" stroke="#465364"/>']
        for i, (label, image) in enumerate(zip(labels, images)):
            x = 58 + i * 119
            parts.append(f'<rect x="{x}" y="112" width="86" height="86" rx="18" fill="#E9EDF0" stroke="#A6B3BE" stroke-width="2"/>')
            parts.append(image_tag(image, x + 11, 123, 64))
            if i in (1, 5):
                parts.append(f'<path d="M{x+2} 156a41 41 0 0 1 82 0v42h-82Z" fill="#19202A" opacity=".68"/>')
                parts.append(f'<text x="{x+43}" y="169" text-anchor="middle" font-family="sans-serif" font-size="18" font-weight="700" fill="#FFFFFF">{("4.2" if i == 1 else "1.8")}</text>')
            parts.append(f'<text x="{x+43}" y="224" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#DDE5EC">{label}</text>')
            parts.append(f'<text x="{x+43}" y="270" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#8FA0B1">{i+1}</text>')
        parts.append('</svg>')
        return "".join(parts)
    width, height = 1040, 430
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" rx="24" fill="#EDF1EF"/><rect x="28" y="24" width="984" height="382" rx="20" fill="#FFFFFF" stroke="#D9E1DC"/>',
             '<text x="54" y="60" font-family="sans-serif" font-size="17" fill="#40554A">Moss reactions · chat and picker sample</text>',
             '<rect x="54" y="86" width="395" height="92" rx="20" fill="#E5F3EA"/><text x="76" y="118" font-family="sans-serif" font-size="15" fill="#31463B">The demo is ready. Pick a reaction:</text><text x="76" y="150" font-family="sans-serif" font-size="12" fill="#6B7B71">Messages keep their accessible text labels.</text>',
             '<rect x="580" y="86" width="376" height="92" rx="20" fill="#F1F3F2"/><text x="604" y="118" font-family="sans-serif" font-size="15" fill="#31463B">Here are twelve Moss reactions.</text><text x="604" y="150" font-family="sans-serif" font-size="12" fill="#6B7B71">The face carries the emotional distinction.</text>',
             '<rect x="54" y="208" width="902" height="158" rx="16" fill="#FAFBFA" stroke="#E0E6E2"/>']
    for i, (label, image) in enumerate(zip(labels, images)):
        col, row = i % 6, i // 6
        x, y = 93 + col * 144, 223 + row * 70
        parts.append(image_tag(image, x, y, 48))
        parts.append(f'<text x="{x+24}" y="{y+62}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#52665A">{label}</text>')
    parts.append('</svg>')
    return "".join(parts)


def render_family(spec_path, output_dir, sizes, renderer="auto", make_context=True):
    spec_path = Path(spec_path).resolve()
    spec = family_report.load_spec(spec_path)
    asset_dir = spec_path.parent
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    renderer_list = render_previews.available_renderers()
    renderer = renderer_list[0] if renderer == "auto" and renderer_list else renderer
    if not renderer or renderer not in renderer_list:
        raise RuntimeError("No supported SVG renderer found. Install rsvg-convert, resvg, Inkscape, or CairoSVG.")
    files = [(asset_dir / member).resolve() for member in spec["members"]]
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(f"family member is missing: {path}")
        report = svg_audit.audit(path)
        if report.get("status") == "error":
            raise ValueError(f"SVG audit failed for {path}: {report['findings']}")
    names = [path.stem for path in files]
    rendered = {}
    for size in sizes:
        rows = []
        for path in files:
            image = output_dir / f"{path.stem}-{size}px.png"
            render_previews.render_file(renderer, str(path), str(image), size)
            rendered.setdefault(path.stem, {})[size] = image
            rows.append({"png": str(image), "label": path.stem, "size": size})
        sheet_svg = output_dir / f"contact-{size}px.svg"
        sheet_png = output_dir / f"contact-{size}px.png"
        sheet_svg.write_text(render_previews.make_sheet(rows, ["#FFFFFF", "#E8EEEA"], f"{spec['family']} · {size}px"), encoding="utf-8")
        render_previews.render_file(renderer, str(sheet_svg), str(sheet_png), 548, 118 + len(rows) * 210)
    if make_context:
        context_size = min(sizes, key=lambda value: abs(value - {"functional-family": 24, "game-ability-family": 64, "expressive-emoji-family": 96}.get(asset_dir.name, value)))
        sample_images = [rendered[name][context_size] for name in names]
        dark_images = None
        if asset_dir.name == "functional-family":
            dark_images = []
            with tempfile.TemporaryDirectory(prefix="iconography-dark-") as temp:
                for name, path in zip(names, files):
                    source = Path(temp) / f"{name}.svg"
                    source.write_text(path.read_text(encoding="utf-8").replace("currentColor", "#F5FBF7"), encoding="utf-8")
                    target = output_dir / f"{name}-dark-{context_size}px.png"
                    render_previews.render_file(renderer, str(source), str(target), context_size)
                    dark_images.append(target)
        context_path = output_dir / "context-preview.svg"
        context_png = output_dir / "context-preview.png"
        context_path.write_text(context_svg(asset_dir.name, names, sample_images, dark_images), encoding="utf-8")
        width = 1040
        height = {"functional-family": 320, "game-ability-family": 330, "expressive-emoji-family": 430}.get(asset_dir.name, 430)
        render_previews.render_file(renderer, str(context_path), str(context_png), width, height)
    print(f"Rendered {len(files)} family members at {', '.join(f'{s}px' for s in sizes)} with {renderer} into {output_dir}")
    if make_context:
        print(f"Context preview: {output_dir / 'context-preview.png'}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", type=Path, help="family directory or family-spec.json")
    parser.add_argument("--out-dir", type=Path, help="output directory (default: <family>/previews)")
    parser.add_argument("--sizes", nargs="+", type=int, help="raster sizes; inferred from family when omitted")
    parser.add_argument("--renderer", default="auto", choices=("auto", "rsvg-convert", "resvg", "inkscape", "cairosvg"))
    parser.add_argument("--no-context", action="store_true", help="omit UI context simulation")
    args = parser.parse_args(argv)
    folder = args.family if args.family.is_dir() else args.family.parent
    spec = args.family / "family-spec.json" if args.family.is_dir() else args.family
    defaults = {"functional-family": [16, 24, 32], "game-ability-family": [32, 48, 64], "expressive-emoji-family": [48, 96, 128]}
    sizes = args.sizes or defaults.get(folder.name, [24, 48, 96])
    if any(size < 1 or size > 8192 for size in sizes):
        parser.error("sizes must be between 1 and 8192")
    try:
        return render_family(spec, args.out_dir or folder / "previews", sizes, args.renderer, not args.no_context)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"Render failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
