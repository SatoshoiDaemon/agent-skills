#!/usr/bin/env python3
"""Audit SVG structure, common active/external content, and approximate geometry."""

import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_core

SVG_NS = "http://www.w3.org/2000/svg"
URL_RE = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(r"@import\b", re.IGNORECASE)
SCHEME_RE = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)
EVENT_RE = re.compile(r"^on[a-z]+$", re.IGNORECASE)
MAX_BYTES = 25 * 1024 * 1024


def local(tag):
    return svg_core.local(tag)


def issue(report, severity, code, message, element=None):
    item = {"severity": severity, "code": code, "message": message}
    if element:
        item["element"] = element
    report["findings"].append(item)


def finish(report):
    report["status"] = "error" if any(item["severity"] == "error" for item in report["findings"]) else "ok"
    return report


def external_reference(value):
    """Treat every non-fragment reference as external for a self-contained static asset."""
    value = value.strip().strip("\"'")
    if not value or value.startswith("#"):
        return False
    return True


def scan_css(value, report, tag):
    if CSS_IMPORT_RE.search(value):
        issue(report, "error", "css-import", "CSS @import can load external content.", tag)
    for match in URL_RE.finditer(value):
        target = match.group(2).strip()
        if external_reference(target):
            issue(report, "error", "external-css-resource", f"CSS url() references non-local content: {target[:100]}", tag)


def parse_viewbox(root, report):
    value = root.get("viewBox")
    if not value:
        issue(report, "warning", "missing-viewbox", "The SVG has no explicit viewBox; predictable scaling may depend on width and height.", "svg")
        return None
    parts = re.split(r"[\s,]+", value.strip())
    try:
        if len(parts) != 4:
            raise ValueError("expected four numbers")
        numbers = [float(part) for part in parts]
        if not all(math.isfinite(number) for number in numbers):
            raise ValueError("values must be finite")
        if numbers[2] <= 0 or numbers[3] <= 0:
            raise ValueError("width and height must be positive")
        return numbers
    except ValueError as exc:
        issue(report, "error", "invalid-viewbox", f"Invalid viewBox {value!r}: {exc}.", "svg")
        return None


def audit(path, max_bytes=MAX_BYTES):
    path = os.path.abspath(path)
    report = {"file": path, "findings": []}
    try:
        size = os.path.getsize(path)
        report["bytes"] = size
        if size > max_bytes:
            issue(report, "error", "file-too-large", f"File is {size} bytes; limit is {max_bytes} bytes.")
            return finish(report)
        with open(path, "rb") as stream:
            raw_bytes = stream.read()
        upper = raw_bytes.upper()
        if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
            issue(report, "error", "xml-declarations", "DTD/entity declarations are refused by this audit and preview workflow.")
            return finish(report)
        root = ET.fromstring(raw_bytes)
    except (OSError, ET.ParseError, ValueError) as exc:
        issue(report, "error", "unreadable-svg", f"Could not safely parse this file: {exc}.")
        return finish(report)

    report["root"] = local(root.tag)
    if local(root.tag) != "svg":
        issue(report, "error", "not-svg-root", "The document root element is not <svg>.")
        return finish(report)
    if root.tag != f"{{{SVG_NS}}}svg":
        issue(report, "warning", "svg-namespace", "The root does not declare the standard SVG namespace.", "svg")

    viewbox = parse_viewbox(root, report)
    if viewbox:
        report["viewBox"] = viewbox
        report["aspectRatio"] = round(viewbox[2] / viewbox[3], 5)

    elements = list(root.iter())
    parents = {child: parent for parent in elements for child in parent}
    counts = {}
    ids = {}
    references = []
    path_commands = 0
    path_data_chars = 0
    path_count = 0
    has_style_text = False
    for element in elements:
        tag = local(element.tag)
        counts[tag] = counts.get(tag, 0) + 1
        if tag == "path":
            path_count += 1
            data = element.get("d", "")
            path_data_chars += len(data)
            path_commands += len(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", data))
            if not data.strip():
                issue(report, "warning", "empty-path", "A <path> has no path data.", tag)
        if tag == "style":
            has_style_text = True
            scan_css("".join(element.itertext()), report, tag)
        if tag == "script":
            issue(report, "error", "script-element", "SVG contains an active <script> element.", tag)
        elif tag == "foreignObject":
            issue(report, "error", "foreign-object", "SVG embeds foreign HTML/XML content.", tag)
        elif tag == "image":
            issue(report, "warning", "image-element", "<image> embeds or links image content; the asset is not purely vector.", tag)
        elif tag in ("filter", "mask", "clipPath"):
            report.setdefault("features", {})[tag] = report.setdefault("features", {}).get(tag, 0) + 1

        element_id = element.get("id")
        if element_id:
            if element_id in ids:
                issue(report, "warning", "duplicate-id", f"Duplicate id {element_id!r}.", tag)
            ids[element_id] = tag

        for raw_name, value in element.attrib.items():
            attr = local(raw_name).lower()
            if EVENT_RE.fullmatch(attr):
                issue(report, "error", "event-handler", f"Inline event handler {raw_name!r} is active content.", tag)
            if attr == "href":
                value = value.strip()
                if value.startswith("#"):
                    references.append((value[1:], tag))
                elif value:
                    if value.lower().startswith("data:"):
                        issue(report, "warning", "embedded-data", "An href uses a data: URI; inspect the embedded media before reuse.", tag)
                    else:
                        issue(report, "error", "external-href", f"href references non-local content: {value[:100]}", tag)
            if "javascript:" in value.lower() or "vbscript:" in value.lower():
                issue(report, "error", "script-uri", f"Attribute {raw_name!r} contains a script URI.", tag)
            if raw_name == "{http://www.w3.org/XML/1998/namespace}base":
                issue(report, "error", "xml-base", "xml:base can change how relative references resolve.", tag)
            if attr == "style":
                scan_css(value, report, tag)
            elif "url(" in value.lower() or "@import" in value.lower():
                scan_css(value, report, tag)

        if element.get("opacity") == "0" or element.get("display", "").lower() == "none" or element.get("visibility", "").lower() == "hidden":
            # Hidden content in definitions is usually intentional; flag only elements outside definition blocks.
            ancestor = parents.get(element)
            in_defs = False
            while ancestor is not None:
                if local(ancestor.tag) in ("defs", "clipPath", "mask", "symbol", "marker", "pattern"):
                    in_defs = True
                    break
                ancestor = parents.get(ancestor)
            if not in_defs:
                issue(report, "info", "hidden-element", "An element is explicitly invisible; confirm it is intentional.", tag)

    for target, source_tag in references:
        if target not in ids:
            issue(report, "warning", "missing-fragment", f"Local reference #{target} has no matching id.", source_tag)

    report["elementCounts"] = dict(sorted(counts.items()))
    report["pathMetrics"] = {
        "paths": path_count,
        "commands": path_commands,
        "pathDataCharacters": path_data_chars,
        "anchorEstimate": None,
    }
    try:
        geometry = svg_core.document_geometry(root)
        report["pathMetrics"]["anchorEstimate"] = geometry["anchors"]
        bbox = geometry["bbox"]
        if bbox:
            report["approximatePathBounds"] = [round(value, 4) for value in bbox]
            report["geometryScope"] = "Sampled shape/path geometry with recognized group transforms; excludes stroke extent, CSS layout, use, text, clipping, masks and filters."
            if viewbox:
                vx, vy, vw, vh = viewbox
                left, top = bbox[0] - vx, bbox[1] - vy
                right, bottom = vx + vw - bbox[2], vy + vh - bbox[3]
                report["approximateMargins"] = {"left": round(left, 4), "top": round(top, 4), "right": round(right, 4), "bottom": round(bottom, 4)}
                tolerance = max(vw, vh) * 1e-5
                if min(left, top, right, bottom) < -tolerance:
                    issue(report, "warning", "approximate-overflow", "Sampled geometry extends beyond the viewBox; inspect clipping in a renderer, including stroke and filter bounds.")
        else:
            report["geometryScope"] = "No supported visible shape geometry was measured."
    except (ValueError, TypeError, IndexError, OverflowError) as exc:
        issue(report, "info", "geometry-not-measured", f"Approximate geometry could not be measured completely: {exc}.")

    try:
        report["colors"] = svg_core.collect_colors(root)
    except (ValueError, TypeError):
        report["colors"] = []

    if not counts.get("title") and not root.get("aria-label") and not root.get("aria-labelledby"):
        issue(report, "info", "no-accessible-name", "No <title> or root accessible-name attribute is present; the host may provide semantics or mark this asset decorative.", "svg")
    if has_style_text:
        issue(report, "info", "style-block", "SVG includes CSS; confirm cascade and embedding behavior in the target consumer.", "style")
    if counts.get("animate") or counts.get("animateMotion") or counts.get("animateTransform") or counts.get("set"):
        issue(report, "warning", "animated-content", "SVG includes declarative animation; verify the runtime and final state.", "svg")
    return finish(report)


def print_report(report):
    print(f"\n{os.path.basename(report['file'])} — {report.get('status', 'error')} ({report.get('bytes', 0)} bytes)")
    if report.get("viewBox"):
        print("viewBox:", " ".join(f"{value:g}" for value in report["viewBox"]))
    if report.get("elementCounts"):
        print("elements:", ", ".join(f"{key}={value}" for key, value in report["elementCounts"].items()))
    metrics = report.get("pathMetrics")
    if metrics:
        print(f"paths={metrics['paths']} commands={metrics['commands']} path-data-chars={metrics['pathDataCharacters']} anchor-estimate={metrics['anchorEstimate']}")
    if report.get("colors"):
        print("colors:", ", ".join(report["colors"]))
    for finding in report["findings"]:
        print(f"{finding['severity'].upper():7s} [{finding['code']}] {finding['message']}")
    if not report["findings"]:
        print("No findings from the static checks.")
    if report.get("geometryScope"):
        print("geometry scope:", report["geometryScope"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="SVG files to inspect")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--fail-on", choices=("never", "error", "warning"), default="never", help="exit 1 when a finding at this severity or higher exists")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES, help="maximum file size to parse (default: 25 MiB)")
    args = parser.parse_args(argv)
    reports = [audit(path, args.max_bytes) for path in args.files]
    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
    else:
        for report in reports:
            print_report(report)
    rank = {"info": 0, "warning": 1, "error": 2}
    threshold = {"never": 3, "error": 2, "warning": 1}[args.fail_on]
    if threshold < 3 and any(rank.get(finding["severity"], 0) >= threshold for report in reports for finding in report["findings"]):
        return 1
    return 2 if any(report.get("status") == "error" for report in reports) and args.fail_on == "never" else 0


if __name__ == "__main__":
    sys.exit(main())
