#!/usr/bin/env python3
"""Explicit Internet Archive search/download helper with per-item rights provenance."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from common import ToolError, emit_json


API = "https://archive.org"
MEDIA_SUFFIXES = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".mpg", ".mpeg", ".mp3", ".wav", ".ogg", ".flac", ".jpg", ".jpeg", ".png", ".tif", ".tiff"}
IDENTIFIER = re.compile(r"^[A-Za-z0-9._-]{1,120}$")


def _get_json(url: str, timeout: int = 30) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": "motion-graphics-skill/1.0 (local media research)"})
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.4 * (attempt + 1))
    raise ToolError(f"could not query Internet Archive metadata: {last_error}")


def search(query: str, rows: int = 10, mediatype: str = "movies") -> dict[str, Any]:
    if not query.strip() or not 1 <= rows <= 100:
        raise ToolError("search requires a non-empty query and rows between 1 and 100")
    # Rights fields are requested, but their presence is not a legal determination.
    q = f"({query}) AND mediatype:{mediatype}"
    params = urllib.parse.urlencode({"q": q, "fl[]": ["identifier", "title", "creator", "year", "licenseurl", "rights", "mediatype"], "rows": rows, "page": 1, "output": "json"}, doseq=True)
    data = _get_json(f"{API}/advancedsearch.php?{params}")
    docs = data.get("response", {}).get("docs", [])
    return {"query": query, "mediatype": mediatype, "result_count": len(docs), "results": docs,
            "rights_note": "Search metadata can be missing, stale, or inaccurate. Check the item page and each file's rights before reuse; Internet Archive availability does not mean public domain.",
            "source": "Internet Archive Advanced Search API"}


def inspect(identifier: str) -> dict[str, Any]:
    if not IDENTIFIER.fullmatch(identifier):
        raise ToolError("identifier must contain only letters, digits, dot, underscore, and hyphen")
    data = _get_json(f"{API}/metadata/{urllib.parse.quote(identifier)}")
    meta = data.get("metadata", {})
    files = []
    for item in data.get("files", []):
        name = item.get("name", "")
        if Path(name).suffix.lower() in MEDIA_SUFFIXES and not item.get("source") == "metadata":
            files.append({"name": name, "size_bytes": _int_or_none(item.get("size")), "format": item.get("format"),
                          "md5": item.get("md5"), "sha1": item.get("sha1"), "source": item.get("source")})
    rights = {key: meta.get(key) for key in ["licenseurl", "rights", "rightsstatement", "mediatype", "title", "creator", "year", "description"] if meta.get(key) is not None}
    return {"identifier": identifier, "item_url": f"https://archive.org/details/{identifier}", "metadata": rights, "candidate_files": files,
            "rights_status": "unverified metadata; human must check item page, license text, and file-specific terms"}


def _int_or_none(value: Any) -> int | None:
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def download(identifier: str, filename: str, output: Path, max_bytes: int = 2_000_000_000) -> dict[str, Any]:
    if not IDENTIFIER.fullmatch(identifier):
        raise ToolError("identifier must contain only letters, digits, dot, underscore, and hyphen")
    if Path(filename).name != filename or not filename:
        raise ToolError("filename must be a single file name from the inspected item")
    details = inspect(identifier)
    found = next((f for f in details["candidate_files"] if f["name"] == filename), None)
    if not found:
        raise ToolError("filename is not listed as a supported media file in item metadata; run inspect first")
    size = found["size_bytes"]
    if size is not None and (size < 0 or size > max_bytes):
        raise ToolError(f"file size {size} exceeds configured limit {max_bytes} bytes")
    url = f"{API}/download/{urllib.parse.quote(identifier)}/{urllib.parse.quote(filename)}"
    request = urllib.request.Request(url, headers={"User-Agent": "motion-graphics-skill/1.0 (local media research)"})
    output.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.md5()
    written = 0
    try:
        with urllib.request.urlopen(request, timeout=60) as response, output.open("wb") as target:
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                written += len(block)
                if written > max_bytes:
                    raise ToolError(f"download exceeded configured limit of {max_bytes} bytes")
                digest.update(block)
                target.write(block)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    expected_md5 = found.get("md5")
    expected_size = found.get("size_bytes")
    valid = (not expected_md5 or digest.hexdigest().lower() == expected_md5.lower()) and (expected_size is None or written == expected_size)
    if not valid:
        output.unlink(missing_ok=True)
        raise ToolError("download failed metadata size or MD5 verification; partial file removed")
    return {"identifier": identifier, "filename": filename, "output": str(output), "size_bytes": written,
            "md5_verified": bool(expected_md5), "item_url": details["item_url"], "rights_metadata": details["metadata"],
            "rights_status": details["rights_status"], "license_review_required": True}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search and retrieve Internet Archive media with explicit rights provenance")
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--rows", type=int, default=10); s.add_argument("--mediatype", default="movies"); s.add_argument("--out")
    s.set_defaults(func=lambda a: emit_json(search(a.query, a.rows, a.mediatype), a.out))
    i = sub.add_parser("inspect"); i.add_argument("identifier"); i.add_argument("--out")
    i.set_defaults(func=lambda a: emit_json(inspect(a.identifier), a.out))
    d = sub.add_parser("download"); d.add_argument("identifier"); d.add_argument("filename"); d.add_argument("output"); d.add_argument("--max-bytes", type=int, default=2_000_000_000); d.add_argument("--out")
    d.set_defaults(func=lambda a: emit_json(download(a.identifier, a.filename, Path(a.output), a.max_bytes), a.out))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = args.func(args)
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    from common import finish_cli
    raise SystemExit(finish_cli(main))
