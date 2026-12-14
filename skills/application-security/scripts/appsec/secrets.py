"""Heuristic local secret-candidate scan with value-safe output."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

from .common import result

PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("private-key-pem", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "high"),
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"), "high"),
    ("github-token-shape", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,255}\b"), "high"),
    ("google-api-key-shape", re.compile(r"\bAIza[0-9A-Za-z_-]{30,50}\b"), "high"),
    ("slack-token-shape", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"), "high"),
    ("generic-secret-assignment", re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|secret[_-]?key)\b\s*[:=]\s*['\"]?([^\s'\"#]{8,})"), "low"),
)
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next"}
MAX_FILES = 20_000
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 128 * 1024 * 1024


def scan(path_text: str) -> dict[str, Any]:
    root = Path(path_text)
    try:
        if not root.exists() or root.is_symlink():
            return result("INCOMPLETE", "Scan path is unavailable or is a symlink.", errors=[{"code": "path_unavailable", "message": "Choose an existing regular file or directory; symlinks are not followed."}], findings=[])
        files: list[Path] = []
        if root.is_file():
            files = [root]
        else:
            for current, directories, names in os.walk(root, followlinks=False):
                directories[:] = sorted(d for d in directories if d not in SKIP_DIRS and not (Path(current) / d).is_symlink())
                for name in sorted(names):
                    candidate = Path(current) / name
                    if not candidate.is_symlink() and candidate.is_file():
                        files.append(candidate)
                        if len(files) >= MAX_FILES:
                            break
                if len(files) >= MAX_FILES:
                    break
    except OSError:
        return result("INCOMPLETE", "Scan path could not be enumerated.", errors=[{"code": "path_read_error", "message": "File system access failed; paths and values omitted."}], findings=[])

    findings: list[dict[str, Any]] = []
    skipped = 0
    scanned = 0
    bytes_read = 0
    budget_exhausted = False
    for file_path in files:
        if bytes_read >= MAX_TOTAL_BYTES:
            budget_exhausted = True
            break
        try:
            remaining_bytes = MAX_TOTAL_BYTES - bytes_read
            read_limit = min(MAX_FILE_BYTES, remaining_bytes)
            with file_path.open("rb") as handle:
                raw = handle.read(read_limit + 1)
            if len(raw) > read_limit:
                bytes_read += read_limit
                skipped += 1
                if read_limit < MAX_FILE_BYTES:
                    budget_exhausted = True
                    break
                continue
            bytes_read += len(raw)
            if b"\0" in raw[:8192]:
                skipped += 1
                continue
            text = raw.decode("utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            skipped += 1
            continue
        scanned += 1
        for line_number, line in enumerate(text.splitlines(), start=1):
            for rule, pattern, confidence in PATTERNS:
                if pattern.search(line):
                    try:
                        relative = file_path.resolve().relative_to(root.resolve()).as_posix() if root.is_dir() else file_path.name
                    except (OSError, ValueError):
                        relative = "[redacted-path]"
                    components = relative.split("/")
                    if any(len(part) > 100 or re.search(r"[A-Za-z0-9_-]{32,}", part) or any(pattern.search(part) for _, pattern, _ in PATTERNS) for part in components):
                        relative = "/".join("[redacted]" if len(part) > 100 or re.search(r"[A-Za-z0-9_-]{32,}", part) or any(pattern.search(part) for _, pattern, _ in PATTERNS) else part for part in components)
                    findings.append({"id": f"SECRET-CANDIDATE-{len(findings) + 1:05d}", "classification": "heuristic_suspicion", "severity": None, "confidence": confidence, "verification_state": "not_verified", "rule_id": rule, "location": {"path": relative, "line": line_number}, "evidence": "[REDACTED]", "message": "Candidate matched a local heuristic; inspect and confirm without copying the value."})
                    break
    return result("INCOMPLETE", "Local heuristic scan completed; neither matches nor silence proves whether credentials exist.", scanned_files=scanned, skipped_files=skipped, bytes_read=bytes_read, truncated=len(files) >= MAX_FILES or budget_exhausted, findings=findings, limitations=["Candidate values, snippets and surrounding source are never emitted.", "Patterns have false positives and false negatives; entropy, encodings, split values, generated artifacts and unrecognized providers may be missed.", "The scan is capped at 20000 files, 2 MiB per file and 128 MiB total; truncated scans are incomplete.", "The scanner does not verify candidates against external services and makes no network requests.", "Hidden build/vendor directories are excluded by default; review the exclusion list for the target repository."])
