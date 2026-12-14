"""Input validation and structured diagnostic helpers."""

from __future__ import annotations

import math
from typing import Any


def obj(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{where} must be an object")
    return value


def arr(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{where} must be an array")
    return value


def text(value: Any, where: str, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise ValueError(f"{where} must be {'a string' if empty else 'a non-empty string'}")
    return value


def number(value: Any, where: str, *, minimum: float = 0.0, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where} must be a number")
    result = float(value)
    if not math.isfinite(result) or result < minimum or (maximum is not None and result > maximum):
        limit = f" and at most {maximum}" if maximum is not None else ""
        raise ValueError(f"{where} must be finite, at least {minimum}{limit}")
    return result


def diagnostic(level: str, code: str, message: str, **context: Any) -> dict[str, Any]:
    result: dict[str, Any] = {"classification": level, "code": code, "message": message}
    if context:
        result["context"] = context
    return result


def buckets() -> dict[str, list[dict[str, Any]]]:
    return {
        "confirmed_violations": [],
        "potential_risks": [],
        "heuristic_suggestions": [],
        "insufficient_information": [],
    }


def add(bag: dict[str, list[dict[str, Any]]], level: str, code: str, message: str, **context: Any) -> None:
    key = {
        "confirmed_violation": "confirmed_violations",
        "potential_risk": "potential_risks",
        "heuristic_suggestion": "heuristic_suggestions",
        "insufficient_information": "insufficient_information",
    }[level]
    bag[key].append(diagnostic(level, code, message, **context))


def counts(bag: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    return {key: len(items) for key, items in bag.items()}

