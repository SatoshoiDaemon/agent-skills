"""Shared, deliberately conservative primitives for the local AppSec CLI."""

from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parents[2]
MAX_INPUT_BYTES = 5 * 1024 * 1024
class DuplicateKeyError(ValueError):
    pass


class InputError(ValueError):
    pass


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise DuplicateKeyError
        obj[key] = value
    return obj


def read_bytes(path: str, *, limit: int = MAX_INPUT_BYTES) -> bytes:
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(limit + 1)
        else:
            with open(path, "rb") as handle:
                raw = handle.read(limit + 1)
    except OSError as exc:
        raise InputError("Unable to read input.") from exc
    if len(raw) > limit:
        raise InputError("Input exceeds the configured size limit.")
    return raw


def parse_json(raw: bytes) -> Any:
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except DuplicateKeyError as exc:
        raise InputError("Input contains a duplicate JSON object key; values were omitted.") from exc
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise InputError("Input is not valid UTF-8 JSON; values were omitted.") from exc


def read_json(path: str, *, limit: int = MAX_INPUT_BYTES) -> Any:
    return parse_json(read_bytes(path, limit=limit))


def safe_identifier(value: Any, *, limit: int = 128) -> str:
    if not isinstance(value, str):
        return "untrusted-identifier"
    value = value.strip()
    if not value or len(value) > limit or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]*", value) is None:
        return "untrusted-identifier"
    return value


def parse_date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def result(status: str, summary: str, **fields: Any) -> dict[str, Any]:
    out: dict[str, Any] = {
        "tool": "application-security",
        "status": status,
        "summary": summary,
        "limitations": [],
    }
    out.update(fields)
    return out


def exit_code(status: str) -> int:
    return {"PASS": 0, "FAIL": 1, "INCOMPLETE": 2, "EXCEPTION": 3}.get(status, 4)


def emit(payload: dict[str, Any], code: int | None = None) -> int:
    print(json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False))
    return exit_code(payload.get("status", "INCOMPLETE")) if code is None else code


def error_result(message: str, *, code: str = "invalid_input") -> dict[str, Any]:
    return result("INCOMPLETE", "Input could not be assessed.", errors=[{"code": code, "message": message}])
