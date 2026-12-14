"""Shared, dependency-free command helpers for the motion-graphics skill."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Sequence


ROOT = Path(__file__).resolve().parents[1]


class ToolError(RuntimeError):
    """An actionable error suitable for reporting to a CLI user."""


def require_program(name: str, purpose: str) -> str:
    path = shutil.which(name)
    if not path:
        raise ToolError(f"{name} is required to {purpose}. Install it separately, then rerun this command.")
    return path


def run_checked(args: Sequence[str], *, purpose: str, timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(args, capture_output=True, text=True, check=False, timeout=timeout)
    except FileNotFoundError as exc:
        raise ToolError(f"Executable not found while trying to {purpose}: {args[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolError(f"Timed out while trying to {purpose} after {timeout} seconds.") from exc
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        tail = "\n".join(detail[-12:])
        raise ToolError(f"Could not {purpose} (exit {result.returncode}).\n{tail}")
    return result


def emit_json(value: Any, out: str | Path | None = None) -> None:
    rendered = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if out:
        path = Path(out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)


def finish_cli(func, argv: list[str] | None = None) -> int:
    try:
        return int(func(argv) or 0)
    except ToolError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def optional_module(name: str) -> dict[str, Any]:
    try:
        module = __import__(name)
        version = getattr(module, "__version__", "installed")
        return {"available": True, "version": str(version)}
    except Exception as exc:  # optional modules may fail during native loading
        return {"available": False, "reason": f"{type(exc).__name__}: {exc}"}
