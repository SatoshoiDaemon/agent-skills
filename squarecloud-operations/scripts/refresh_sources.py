#!/usr/bin/env python3
"""Refresh Square Cloud docs, OpenAPI, volatile docs, and official GitHub releases.

Usage:
  python3 scripts/refresh_sources.py --output /tmp/squarecloud-refresh
  python3 scripts/refresh_sources.py --output ./source-refresh --download-pages
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

INDEX_URL = "https://docs.squarecloud.app/llms.txt"
OPENAPI_URL = "https://api.squarecloud.app/v2/openapi.json"
VOLATILE_DOCS = {
    "changelog": "https://docs.squarecloud.app/en/changelog.md",
    "runtimes": "https://docs.squarecloud.app/en/runtimes/introduction.md",
    "plans": "https://docs.squarecloud.app/en/platform/plans.md",
    "platform-limits": "https://docs.squarecloud.app/en/platform/limitations-and-restrictions.md",
    "api-errors": "https://docs.squarecloud.app/en/api-reference/errors.md",
    "api-rate-limits": "https://docs.squarecloud.app/en/api-reference/limitations-and-restrictions.md",
    "cli-reference": "https://docs.squarecloud.app/en/cli-reference/quickstart.md",
    "mcp-tools": "https://docs.squarecloud.app/en/mcp/tools.md",
}
WATCH_REPOS = (
    "cli",
    "sdk-api-js",
    "sdk-api-py",
    "sdk-api-go",
    "sdk-blob-js",
    "api-types",
    "github-action",
    "vscode-extension",
)
LINK_RE = re.compile(r"^- \[([^\]]+)\]\((https://docs\.squarecloud\.app/[^)]+)\)(?::\s*(.*))?$", re.M)


def request_bytes(url: str, timeout: int = 30, accept: str | None = None):
    headers = {
        "User-Agent": "squarecloud-operations-skill-source-refresh/1.0",
        "Cache-Control": "no-cache",
    }
    if accept:
        headers["Accept"] = accept
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
        charset = response.headers.get_content_charset() or "utf-8"
        return response.status, response.headers.get("Content-Type", ""), body, {
            "etag": response.headers.get("ETag", ""),
            "last_modified": response.headers.get("Last-Modified", ""),
            "charset": charset,
            "final_url": response.geturl(),
        }


def fetch_retry(url: str, attempts: int = 3, accept: str | None = None):
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return request_bytes(url, accept=accept)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(1 + attempt)
    raise RuntimeError(f"Could not retrieve {url}: {last_error}")


def safe_name(url: str) -> str:
    path = url.removeprefix("https://docs.squarecloud.app/").split("?", 1)[0]
    return re.sub(r"[^A-Za-z0-9._-]+", "__", path)


def save_doc(output: Path, key: str, url: str) -> dict:
    try:
        status, content_type, body, headers = fetch_retry(url)
        actual_url = url
        extension = ".md"
    except RuntimeError as markdown_error:
        actual_url = url[:-3] if url.endswith(".md") else url
        try:
            status, content_type, body, headers = fetch_retry(
                actual_url, accept="text/html,application/xhtml+xml"
            )
            extension = ".html"
        except RuntimeError as html_error:
            return {
                "key": key,
                "url": url,
                "status": "unavailable",
                "markdown_error": str(markdown_error),
                "html_error": str(html_error),
            }
    folder = output / "docs"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (safe_name(actual_url) + extension)
    path.write_bytes(body)
    return {
        "key": key,
        "url": url,
        "retrieved_url": actual_url,
        "status": status,
        "content_type": content_type,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "etag": headers.get("etag", ""),
        "path": str(path),
    }


def github_release(repo: str) -> dict:
    api_url = f"https://api.github.com/repos/squarecloudofc/{repo}/releases/latest"
    api_error = ""
    try:
        status, content_type, body, headers = fetch_retry(
            api_url, attempts=1, accept="application/vnd.github+json"
        )
        data = json.loads(body)
        return {
            "repository": f"squarecloudofc/{repo}",
            "url": data.get("html_url", ""),
            "tag_name": data.get("tag_name", ""),
            "name": data.get("name", ""),
            "published_at": data.get("published_at", ""),
            "retrieved_status": status,
            "source": "GitHub releases API",
            "etag": headers.get("etag", ""),
        }
    except (RuntimeError, json.JSONDecodeError) as exc:
        api_error = str(exc)

    # GitHub's public release page is a useful fallback when the unauthenticated
    # REST API rate limit is exhausted. Its redirect URL carries the tag name.
    html_url = f"https://github.com/squarecloudofc/{repo}/releases/latest"
    try:
        status, content_type, body, headers = fetch_retry(
            html_url, attempts=1, accept="text/html,application/xhtml+xml"
        )
        final_url = headers.get("final_url", html_url)
        match = re.search(r"/releases/tag/([^/?#]+)", final_url)
        tag = match.group(1) if match else ""
        page_title = re.search(rb"<title>(.*?)</title>", body, re.I | re.S)
        name = page_title.group(1).decode("utf-8", "replace").strip() if page_title else ""
        name = re.sub(r"\s+", " ", name)
        published = re.search(rb'<relative-time[^>]+datetime="([^"]+)"', body, re.I)
        return {
            "repository": f"squarecloudofc/{repo}",
            "url": final_url,
            "tag_name": tag,
            "name": name,
            "published_at": published.group(1).decode() if published else "",
            "retrieved_status": status,
            "source": "GitHub release HTML fallback",
            "api_error": api_error,
            "etag": headers.get("etag", ""),
        }
    except RuntimeError as html_error:
        return {
            "repository": f"squarecloudofc/{repo}",
            "retrieved_status": "unavailable",
            "api_error": api_error,
            "html_error": str(html_error),
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Directory for retrieved evidence")
    parser.add_argument(
        "--download-pages",
        action="store_true",
        help="Fetch every English Markdown page and fall back to its HTML URL when Markdown fails",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    retrieved = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    _, _, index_bytes, index_headers = fetch_retry(INDEX_URL)
    index_text = index_bytes.decode(index_headers["charset"], errors="replace")
    (args.output / "llms.txt").write_bytes(index_bytes)

    _, _, api_bytes, api_headers = fetch_retry(OPENAPI_URL)
    api_data = json.loads(api_bytes)
    (args.output / "openapi.json").write_bytes(api_bytes)

    watched_docs = [save_doc(args.output, key, url) for key, url in VOLATILE_DOCS.items()]
    releases = [github_release(repo) for repo in WATCH_REPOS]

    pages = []
    seen: set[str] = set()
    for match in LINK_RE.finditer(index_text):
        title, url, summary = match.groups()
        if "/en/" not in url or not url.endswith(".md") or url in seen:
            continue
        seen.add(url)
        record = {
            "title": title,
            "url": url,
            "summary": (summary or "").strip(),
            "retrieved_at_utc": retrieved,
            "status": "indexed; not fetched",
        }
        if args.download_pages:
            record.update(save_doc(args.output, safe_name(url), url))
        pages.append(record)

    manifest = {
        "retrieved_at_utc": retrieved,
        "index_url": INDEX_URL,
        "index_etag": index_headers.get("etag", ""),
        "index_lines": len(index_text.splitlines()),
        "openapi_url": OPENAPI_URL,
        "openapi_version": api_data.get("openapi"),
        "api_version": api_data.get("info", {}).get("version"),
        "openapi_etag": api_headers.get("etag", ""),
        "openapi_sha256": hashlib.sha256(api_bytes).hexdigest(),
        "english_markdown_pages": len(pages),
        "pages_downloaded": bool(args.download_pages),
        "volatile_docs": watched_docs,
        "github_latest_releases": releases,
        "pages": pages,
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Index: {len(pages)} English Markdown entries; {manifest['index_lines']} lines")
    print(f"OpenAPI: {manifest['openapi_version']} / API {manifest['api_version']} / {manifest['openapi_sha256']}")
    print(f"Volatile documentation fetched: {sum(d.get('status') == 200 for d in watched_docs)}/{len(watched_docs)}")
    available_releases = sum(r.get("retrieved_status") == 200 for r in releases)
    print(f"Official GitHub latest releases fetched: {available_releases}/{len(releases)}")
    print(f"Output: {args.output.resolve()}")
    failures = [d for d in watched_docs if d.get("status") != 200]
    if args.download_pages:
        failures.extend(p for p in pages if p.get("status") not in (200,))
    if failures:
        print(f"Unavailable sources: {len(failures)} (see manifest.json)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
