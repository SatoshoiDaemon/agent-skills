#!/usr/bin/env python3
"""Preflight a Square Cloud ZIP before upload; reports paths only, never file contents."""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import PurePosixPath

CONFIG_NAMES = {"squarecloud.app", "squarecloud.config"}
SENSITIVE_NAMES = {".env", ".env.local", "id_rsa", "id_ed25519", "credentials.json", "service-account.json"}
DEFAULT_EXCLUDES = {"node_modules", ".git", ".github", ".vscode", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to the ZIP that will be uploaded")
    args = parser.parse_args()
    try:
        zf = zipfile.ZipFile(args.archive)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"ERROR: cannot read ZIP: {exc}")
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    names: list[str] = []
    for entry in zf.infolist():
        normalized = entry.filename.replace("\\", "/")
        path = PurePosixPath(normalized)
        if path.is_absolute() or ".." in path.parts:
            errors.append(f"unsafe archive path: {entry.filename}")
            continue
        if entry.is_dir():
            continue
        names.append(normalized)

    configs = [n for n in names if PurePosixPath(n).name in CONFIG_NAMES]
    root_configs = [n for n in configs if "/" not in n]
    if not root_configs:
        errors.append("no squarecloud.app or squarecloud.config at archive root")
    elif len(root_configs) > 1:
        errors.append("multiple Square Cloud config files at archive root")
    if any("/" in n for n in configs):
        warnings.append("nested config file found; Square Cloud reads the archive-root config")

    if len(root_configs) == 1:
        config_name = root_configs[0]
        try:
            content = zf.read(config_name).decode("utf-8", errors="replace")
        except KeyError:
            content = ""
        values: dict[str, str] = {}
        for line_num, line in enumerate(content.splitlines(), 1):
            if not line or line.lstrip().startswith("#"):
                continue
            if "=" not in line:
                errors.append(f"{config_name}:{line_num}: expected KEY=VALUE")
                continue
            key, value = line.split("=", 1)
            if key != key.upper() or key.strip() != key or value.startswith(" ") or value.startswith("\t"):
                errors.append(f"{config_name}:{line_num}: keys must be uppercase and values must not have leading whitespace")
            if " =" in line or "= " in line:
                errors.append(f"{config_name}:{line_num}: no spaces around equals")
            values[key] = value
        for required in ("MEMORY", "VERSION", "DISPLAY_NAME"):
            if not values.get(required):
                errors.append(f"{config_name}: missing required {required}")
        if values.get("VERSION") and values["VERSION"] not in {"recommended", "latest"}:
            errors.append(f"{config_name}: VERSION must be recommended or latest")
        if values.get("MEMORY") and not re.fullmatch(r"\d+", values["MEMORY"]):
            errors.append(f"{config_name}: MEMORY must be an integer in MB")
        main_file = values.get("MAIN")
        if not main_file and not values.get("RUNTIME"):
            errors.append(f"{config_name}: MAIN is required unless RUNTIME is set")
        if main_file and main_file not in names:
            errors.append(f"{config_name}: MAIN path {main_file!r} is not present in the archive")

    if ".gitignore" in names and "squarecloud.ignore" not in names:
        warnings.append(".gitignore is present but Square Cloud packaging uses squarecloud.ignore")
    if any("squarecloud.ignore" in n and "/" in n for n in names):
        warnings.append("nested squarecloud.ignore found; only the app-root ignore file applies")
    sensitive_lower = {item.lower() for item in SENSITIVE_NAMES}
    excluded_lower = {item.lower() for item in DEFAULT_EXCLUDES}
    for name in names:
        path = PurePosixPath(name)
        lower_parts = {part.lower() for part in path.parts}
        base = path.name.lower()
        if base in sensitive_lower or base.startswith(".env."):
            warnings.append(f"potential secret/config file included: {name}")
        if any(part in excluded_lower for part in lower_parts):
            warnings.append(f"Square Cloud CLI normally excludes this path; verify package behavior: {name}")

    zf.close()
    for warning in warnings:
        print("WARN:", warning)
    for error in errors:
        print("ERROR:", error)
    if errors:
        print(f"Package preflight failed: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"Package preflight passed: {len(names)} files, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
