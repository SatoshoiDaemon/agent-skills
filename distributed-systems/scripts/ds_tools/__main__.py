"""JSON command line interface for the distributed-systems teaching tools."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

from . import __version__
from . import capacity, consistency, failure_matrix, faults, idempotency, partitioning, queueing, retry, state_machine


TOOLS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "fault-sim": faults.simulate,
    "queue-sim": queueing.simulate,
    "idempotency": idempotency.test,
    "consistency": consistency.check,
    "partitioning": partitioning.analyze,
    "retry": retry.analyze,
    "capacity": capacity.calculate,
    "state-machine": state_machine.verify,
    "failure-matrix": failure_matrix.generate,
}


def _reject_non_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run deterministic distributed-systems models using JSON input.")
    subparsers = parser.add_subparsers(dest="tool", required=True)
    for name in TOOLS:
        child = subparsers.add_parser(name)
        child.add_argument("--input", "-i", default="-", help="JSON input path, or - for standard input")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        data = json.loads(raw, parse_constant=_reject_non_json_constant)
        if not isinstance(data, dict):
            raise ValueError("top-level JSON input must be an object")
        result = TOOLS[args.tool](data)
        output = {"tool": args.tool, "version": __version__, "result": result}
        print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
        return 0
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        output = {"tool": args.tool, "version": __version__, "error": {"type": type(exc).__name__, "message": str(exc)}}
        print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
