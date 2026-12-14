"""Portable JSON CLI for the CI/CD engineering toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from . import analyze as analysis
from . import cost, executions, github_actions
from .common import obj


def _read_json(path: str) -> Any:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    return json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON constant: {value}")))


def _pipeline_from(args: argparse.Namespace) -> dict[str, Any]:
    if getattr(args, "github_actions", False):
        return github_actions.load(args.input)
    raw = _read_json(args.input)
    if not isinstance(raw, dict):
        raise ValueError("top-level JSON must be an object")
    return raw


def _print(output: Any) -> None:
    print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze pipelines, estimate monthly CI/CD minutes, and enforce the budget gate.")
    subs = parser.add_subparsers(dest="command", required=True)
    parse = subs.add_parser("parse", help="convert GitHub Actions YAML into normalized JSON")
    parse.add_argument("path", help="workflow YAML file or directory")
    parse.add_argument("--output", "-o", default="-", help="write JSON to file or stdout")
    analyze = subs.add_parser("analyze", help="validate structure, dependencies, critical paths, and heuristics")
    analyze.add_argument("--input", "-i", required=True, help="normalized pipeline JSON")
    audit = subs.add_parser("audit", help="audit GitHub Actions YAML or normalized JSON")
    audit.add_argument("--input", "-i", required=True, help="normalized JSON file or YAML path with --github-actions")
    audit.add_argument("--github-actions", action="store_true", help="parse input as GitHub Actions YAML")
    audit.add_argument("--fail-on-findings", action="store_true", help="exit 1 when any confirmed violation or potential risk exists")
    estimate = subs.add_parser("estimate", help="estimate monthly use; exits non-zero when over budget or incomplete")
    estimate.add_argument("--input", "-i", required=True, help="budget model JSON")
    compare = subs.add_parser("compare", help="compare two monthly budget models")
    compare.add_argument("--input", "-i", required=True, help="JSON with baseline and candidate budget models")
    compare_runs = subs.add_parser("compare-runs", help="compare supplied run samples without treating them as monthly projections")
    compare_runs.add_argument("--input", "-i", required=True, help="JSON with baseline and candidate run samples")
    affected = subs.add_parser("affected", help="map changed paths to declared monorepo components")
    affected.add_argument("--input", "-i", required=True, help="JSON with changed_paths and components")
    validate = subs.add_parser("validate", help="validate normalized pipeline JSON")
    validate.add_argument("--input", "-i", required=True, help="normalized pipeline JSON")
    args = parser.parse_args(argv)
    try:
        if args.command == "parse":
            result = github_actions.load(args.path)
            output = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
            if args.output == "-":
                print(output)
            else:
                Path(args.output).write_text(output + "\n", encoding="utf-8")
            return 0
        if args.command == "analyze":
            _print(analysis.analyze(_pipeline_from(args)))
            return 0
        if args.command == "audit":
            result = analysis.analyze(_pipeline_from(args))
            _print(result)
            if args.fail_on_findings and (result["diagnostics"]["confirmed_violations"] or result["diagnostics"]["potential_risks"]):
                return 1
            return 0
        if args.command == "estimate":
            result = cost.estimate(_read_json(args.input))
            _print(result)
            return {"pass": 0, "fail": 1, "incomplete": 2}[result["budget"]["gate"]]
        if args.command == "compare":
            config = obj(_read_json(args.input), "input")
            _print(cost.compare(config.get("baseline"), config.get("candidate")))
            return 0
        if args.command == "compare-runs":
            _print(executions.compare(_read_json(args.input)))
            return 0
        if args.command == "affected":
            config = obj(_read_json(args.input), "input")
            _print(analysis.affected_components(config.get("changed_paths"), config.get("components")))
            return 0
        if args.command == "validate":
            result = analysis.validate_pipeline(_read_json(args.input))
            _print({"tool": "validate", "valid": True, "schema_version": result["schema_version"], "provider": result["provider"]})
            return 0
        raise ValueError(f"unknown command: {args.command}")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        _print({"tool": getattr(args, "command", "cicd-tools"), "version": __version__,
                "error": {"type": type(exc).__name__, "message": str(exc)}})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

