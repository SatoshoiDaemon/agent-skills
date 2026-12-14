"""Small validator for the JSON Schema subset used by bundled schemas.

This is not a general JSON Schema implementation. The supported subset is
listed in scripts/README.md; unsupported schema keywords fail closed.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .common import BASE

SCHEMA_DIR = BASE / "assets" / "schemas"
SUPPORTED_KEYWORDS = {
    "$ref", "$schema", "$id", "$defs", "title", "description", "default",
    "type", "const", "enum", "required", "properties", "additionalProperties",
    "minLength", "maxLength", "pattern", "format", "minimum", "maximum",
    "minItems", "maxItems", "uniqueItems", "items", "allOf", "if", "then",
}


def _load_schema(path: Path) -> dict[str, Any]:
    try:
        resolved = path.resolve()
        if not resolved.is_relative_to(SCHEMA_DIR.resolve()):
            raise ValueError
        return json.loads(resolved.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise RuntimeError("Bundled schema is missing or invalid.") from exc


def _check_format(value: str, fmt: str) -> bool:
    if fmt == "date":
        try:
            return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)) and date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False
    if fmt == "date-time":
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value) is None:
            return False
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True
        except ValueError:
            return False
    if fmt == "uri":
        return ":" in value
    return False


def validate(instance: Any, schema_path: Path) -> list[dict[str, str]]:
    root_path = schema_path.resolve()
    root = _load_schema(root_path)
    errors: list[dict[str, str]] = []

    def add(code: str, pointer: str, message: str) -> None:
        if len(errors) < 500:
            errors.append({"code": code, "pointer": pointer, "message": message})

    def resolve_ref(ref: str, current_path: Path) -> tuple[dict[str, Any], Path]:
        if ref.startswith("#/"):
            target: Any = root if current_path.resolve() == root_path else _load_schema(current_path)
            for token in ref[2:].split("/"):
                token = token.replace("~1", "/").replace("~0", "~")
                if not isinstance(target, dict) or token not in target:
                    raise RuntimeError("Bundled schema has an invalid local reference.")
                target = target[token]
            if not isinstance(target, dict):
                raise RuntimeError("Bundled schema reference is not an object.")
            return target, current_path
        file_part, _, fragment = ref.partition("#")
        target_path = (current_path.parent / file_part).resolve()
        target_root = _load_schema(target_path)
        target: Any = target_root
        if fragment.startswith("/"):
            for token in fragment[1:].split("/"):
                token = token.replace("~1", "/").replace("~0", "~")
                if not isinstance(target, dict) or token not in target:
                    raise RuntimeError("Bundled schema has an invalid external reference.")
                target = target[token]
        if not isinstance(target, dict):
            raise RuntimeError("Bundled schema reference is not an object.")
        return target, target_path

    def walk(value: Any, spec: dict[str, Any], pointer: str, current_path: Path, depth: int = 0) -> None:
        if depth > 80:
            add("schema_depth_limit", pointer, "Schema nesting exceeds the validator limit.")
            return
        unsupported = set(spec) - SUPPORTED_KEYWORDS
        if unsupported:
            raise RuntimeError("Bundled schema uses a keyword unsupported by the local validator.")
        if "$ref" in spec:
            ref = spec["$ref"]
            if not isinstance(ref, str):
                raise RuntimeError("Bundled schema reference is invalid.")
            target, target_path = resolve_ref(ref, current_path)
            walk(value, target, pointer, target_path, depth + 1)
            return
        expected = spec.get("type")
        types = expected if isinstance(expected, list) else [expected] if expected else []
        if types:
            valid = False
            for kind in types:
                if kind == "null" and value is None:
                    valid = True
                elif kind == "object" and isinstance(value, dict):
                    valid = True
                elif kind == "array" and isinstance(value, list):
                    valid = True
                elif kind == "string" and isinstance(value, str):
                    valid = True
                elif kind == "boolean" and isinstance(value, bool):
                    valid = True
                elif kind == "integer" and isinstance(value, int) and not isinstance(value, bool):
                    valid = True
                elif kind == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
                    valid = True
            if not valid:
                add("schema_type_mismatch", pointer, "Value has an unsupported type for this field.")
                return
        if "const" in spec and value != spec["const"]:
            add("schema_const_mismatch", pointer, "Value does not match the required constant.")
        if "enum" in spec and value not in spec["enum"]:
            add("schema_enum_mismatch", pointer, "Value is outside the permitted set.")
        if isinstance(value, str):
            if len(value) < spec.get("minLength", 0):
                add("schema_min_length", pointer, "String is shorter than the schema minimum.")
            if len(value) > spec.get("maxLength", 1_000_000):
                add("schema_max_length", pointer, "String is longer than the schema maximum.")
            pattern = spec.get("pattern")
            if pattern and re.search(pattern, value) is None:
                add("schema_pattern_mismatch", pointer, "String does not match the required format.")
            if "format" in spec and not _check_format(value, spec["format"]):
                add("schema_format_invalid", pointer, "String does not match the declared format.")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in spec and value < spec["minimum"]:
                add("schema_minimum", pointer, "Number is below the schema minimum.")
            if "maximum" in spec and value > spec["maximum"]:
                add("schema_maximum", pointer, "Number is above the schema maximum.")
        if isinstance(value, list):
            if len(value) < spec.get("minItems", 0):
                add("schema_min_items", pointer, "Array has fewer items than the schema minimum.")
            if len(value) > spec.get("maxItems", 100_000):
                add("schema_max_items", pointer, "Array has more items than the schema maximum.")
            if spec.get("uniqueItems") and len({json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value}) != len(value):
                add("schema_unique_items", pointer, "Array contains duplicate items.")
            item_schema = spec.get("items")
            if isinstance(item_schema, dict):
                for index, item in enumerate(value):
                    walk(item, item_schema, f"{pointer}/{index}", current_path, depth + 1)
        if isinstance(value, dict):
            for required in spec.get("required", []):
                if required not in value:
                    add("schema_required_missing", f"{pointer}/{required}", "Required field is missing.")
            properties = spec.get("properties", {})
            additional = spec.get("additionalProperties")
            if additional is False:
                for key in value:
                    if key not in properties:
                        # Property names come from the submitted document and can
                        # themselves contain credentials or other sensitive data.
                        # Keep schema diagnostics useful without echoing them.
                        add("schema_additional_property", f"{pointer}/*", "Property is not declared by the schema.")
            for key, child in properties.items():
                if key in value and isinstance(child, dict):
                    walk(value[key], child, f"{pointer}/{key}", current_path, depth + 1)
            if isinstance(additional, dict):
                for key, extra_value in value.items():
                    if key not in properties:
                        # Additional-property names are untrusted input too.
                        walk(extra_value, additional, f"{pointer}/*", current_path, depth + 1)
        for child in spec.get("allOf", []):
            walk(value, child, pointer, current_path, depth + 1)
        if "if" in spec and "then" in spec:
            before = len(errors)
            walk(value, spec["if"], pointer, current_path, depth + 1)
            matches = len(errors) == before
            del errors[before:]
            if matches:
                walk(value, spec["then"], pointer, current_path, depth + 1)

    walk(instance, root, "", root_path)
    return errors
