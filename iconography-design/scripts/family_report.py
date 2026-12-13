#!/usr/bin/env python3
"""Compare declared family tokens with local SVG assets; reports observations, not design quality."""

import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_audit
import svg_core


def normalized_palette(values):
    result = set()
    for value in values or []:
        color = svg_core.normalize_color(str(value))
        if color:
            result.add(color.lower())
    return result


def effective_value(element, parents, name):
    node = element
    while node is not None:
        value = svg_core.style_props(node).get(name, node.get(name))
        if value and value.strip().lower() != "inherit":
            return value.strip()
        node = parents.get(node)
    return None


def numeric_width(value):
    if not value:
        return None
    match = re.fullmatch(r"\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*(?:px)?\s*", value)
    if not match:
        return None
    number = float(match.group(1))
    return number if math.isfinite(number) else None


def inspect_asset(path, constraints):
    static = svg_audit.audit(path)
    result = {"file": os.path.abspath(path), "staticStatus": static.get("status"), "summary": {}}
    if static.get("status") == "error":
        result["findings"] = static["findings"]
        result["constraints"] = {"status": "not-checked", "findings": []}
        return result
    try:
        _, root = svg_core.load_svg(path)
    except (OSError, ET.ParseError, ValueError) as exc:
        result["staticStatus"] = "error"
        result["findings"] = [{"severity": "error", "code": "parse-error", "message": str(exc)}]
        result["constraints"] = {"status": "not-checked", "findings": []}
        return result

    geometry = svg_core.document_geometry(root)
    report = result["summary"]
    report["viewBox"] = svg_core.view_box(root)
    report["colors"] = svg_core.collect_colors(root)
    report["elementCounts"] = svg_core.element_counts(root)
    report["pathMetricsApproximate"] = {"anchorEstimate": geometry["anchors"], "pathCount": report["elementCounts"].get("path", 0)}
    if geometry["bbox"]:
        report["approximatePathBounds"] = [round(value, 4) for value in geometry["bbox"]]

    parents = {child: parent for parent in root.iter() for child in parent}
    widths = set()
    unknown_widths = []
    for element in root.iter():
        if not effective_value(element, parents, "stroke") or effective_value(element, parents, "stroke").lower() == "none":
            continue
        raw = effective_value(element, parents, "stroke-width") or "1"
        value = numeric_width(raw)
        if value is None:
            unknown_widths.append(raw)
        else:
            widths.add(value)
    report["strokeWidthsObserved"] = sorted(widths)
    if unknown_widths:
        report["strokeWidthsNotParsed"] = sorted(set(unknown_widths))

    findings = []
    expected_viewbox = constraints.get("viewBox")
    if expected_viewbox is not None:
        actual = report["viewBox"]
        matches = bool(actual and len(expected_viewbox) == 4 and all(math.isclose(float(a), float(b), rel_tol=1e-6, abs_tol=1e-6) for a, b in zip(actual, expected_viewbox)))
        if not matches:
            findings.append({"code": "viewbox-mismatch", "expected": expected_viewbox, "actual": actual})

    expected_colors = normalized_palette(constraints.get("palette"))
    if expected_colors:
        actual_colors = normalized_palette(report["colors"])
        extra = sorted(actual_colors - expected_colors)
        if extra:
            findings.append({"code": "colors-outside-declared-palette", "observed": extra, "approved": sorted(expected_colors)})

    expected_widths = constraints.get("strokeWidths")
    if expected_widths is not None:
        approved = {float(value) for value in expected_widths}
        extra = sorted(value for value in widths if not any(math.isclose(value, allowed, rel_tol=1e-6, abs_tol=1e-6) for allowed in approved))
        if extra:
            findings.append({"code": "stroke-width-outside-declared-set", "observed": extra, "approved": sorted(approved)})

    result["constraints"] = {"status": "declared-token-match" if not findings else "declared-token-difference", "findings": findings}
    result["analysisLimit"] = "CSS selectors/custom properties, inherited renderer behavior, strokes in geometry bounds, filters, masks, <use>, path appearance, and visual similarity are not fully evaluated."
    return result


def load_spec(path):
    with open(path, encoding="utf-8") as stream:
        spec = json.load(stream)
    if not isinstance(spec, dict) or spec.get("schemaVersion") != 1:
        raise ValueError("family spec must be an object with schemaVersion: 1")
    members = spec.get("members")
    if not isinstance(members, list) or not members or not all(isinstance(value, str) and value for value in members):
        raise ValueError("family spec needs a non-empty members array of relative SVG paths")
    constraints = spec.get("constraints", {})
    if not isinstance(constraints, dict):
        raise ValueError("constraints must be an object")
    if "viewBox" in constraints and (not isinstance(constraints["viewBox"], list) or len(constraints["viewBox"]) != 4):
        raise ValueError("constraints.viewBox must contain four numbers")
    for field in ("palette", "strokeWidths"):
        if field in constraints and not isinstance(constraints[field], list):
            raise ValueError(f"constraints.{field} must be an array")
    return spec


def build_report(spec_path):
    spec = load_spec(spec_path)
    base = os.path.dirname(os.path.abspath(spec_path))
    rows = [inspect_asset(os.path.join(base, member), spec.get("constraints", {})) for member in spec["members"]]
    differences = sum(bool(row.get("constraints", {}).get("findings")) for row in rows)
    errors = sum(row.get("staticStatus") == "error" for row in rows)
    return {
        "family": spec.get("family", "unnamed family"),
        "schemaVersion": 1,
        "members": rows,
        "summary": {"memberCount": len(rows), "staticErrorCount": errors, "declaredTokenDifferenceCount": differences},
        "interpretation": "Token differences are prompts for review, not proof of inconsistency or low quality. A deliberate exception may be correct.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="family-spec JSON file")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="exit 1 on static errors or declared-token differences")
    args = parser.parse_args(argv)
    try:
        report = build_report(args.spec)
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"Could not read family spec: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Family: {report['family']} ({report['summary']['memberCount']} members)")
        for member in report["members"]:
            print(f"\n- {os.path.basename(member['file'])}: static={member.get('staticStatus')}, tokens={member['constraints']['status']}")
            summary = member.get("summary", {})
            print(f"  viewBox={summary.get('viewBox')} colors={summary.get('colors')} stroke-widths={summary.get('strokeWidthsObserved')}")
            for finding in member["constraints"]["findings"]:
                print(f"  DIFFERENCE [{finding['code']}] {finding}")
            if member.get("analysisLimit"):
                print(f"  limit: {member['analysisLimit']}")
        print("\nDifferences are review prompts, not aesthetic scores.")
    if args.strict and (report["summary"]["staticErrorCount"] or report["summary"]["declaredTokenDifferenceCount"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
