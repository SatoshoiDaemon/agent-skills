"""Validation helpers shared by the JSON command-line tools."""

from __future__ import annotations

import json
import math
from typing import Any


def mapping(value: Any, where: str = "input") -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{where} must be a JSON object")
    return value


def sequence(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{where} must be a JSON array")
    return value


def string(value: Any, where: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str) or (nonempty and not value):
        raise ValueError(f"{where} must be a {'non-empty ' if nonempty else ''}string")
    return value


def number(value: Any, where: str, *, minimum: float | None = None,
           maximum: float | None = None, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{where} must be finite")
    if minimum is not None and result < minimum:
        raise ValueError(f"{where} must be at least {minimum}")
    if maximum is not None and result > maximum:
        raise ValueError(f"{where} must be at most {maximum}")
    if not allow_zero and result == 0:
        raise ValueError(f"{where} must be greater than zero")
    return result


def integer(value: Any, where: str, *, minimum: int | None = None,
            maximum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{where} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{where} must be at least {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{where} must be at most {maximum}")
    return value


def json_key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def require_fields(obj: dict[str, Any], fields: tuple[str, ...], where: str = "input") -> None:
    missing = [field for field in fields if field not in obj]
    if missing:
        raise ValueError(f"{where} is missing required field(s): {', '.join(missing)}")
