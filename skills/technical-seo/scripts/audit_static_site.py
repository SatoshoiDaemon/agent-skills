#!/usr/bin/env python3
"""Inspect local static HTML and XML artifacts without network access."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlsplit

TOOL_VERSION = "1.0.0"
MAX_HTML_BYTES = 5 * 1024 * 1024
MAX_SITEMAP_BYTES = 50_000_000
MAX_URLS_PER_SITEMAP = 50_000
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
REFERENCE_BY_CATEGORY = {
    "crawlability": "references/crawlability.md",
    "indexability": "references/indexability.md",
    "metadata": "references/metadata.md",
    "structured-data": "references/structured-data.md",
    "sitemaps": "references/sitemaps.md",
}
IMPACT_BY_CATEGORY = {
    "crawlability": "May affect discovery or fetching; affected crawler behavior and site-wide scope are not established by a local file scan.",
    "indexability": "May affect canonicalization or search eligibility if the route is public and fetchable; actual indexation was not measured.",
    "metadata": "May affect page labeling or result previews; search engines may rewrite displayed titles and snippets.",
    "structured-data": "May prevent parsing of this JSON-LD block; schema meaning and rich-result eligibility were not checked.",
    "sitemaps": "May make the local sitemap unusable or less reliable; URL fetchability and indexation were not checked.",
}


def compact(value: str) -> str:
    return " ".join(value.split())


def safe_relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except (OSError, ValueError):
        return path.name


def file_url(relative: str, base_url: str | None) -> str:
    if not base_url:
        return relative
    path = Path(relative)
    if path.name.lower() == "index.html":
        route = path.parent.as_posix()
        if route == ".":
            route = ""
        else:
            route += "/"
    else:
        route = relative
    return urljoin(base_url.rstrip("/") + "/", route)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_values: list[list[str]] = []
        self.active_title: list[str] | None = None
        self.title_count = 0
        self.title_depth = 0
        self.meta: dict[str, list[str]] = defaultdict(list)
        self.canonicals: list[str] = []
        self.base_hrefs: list[str] = []
        self.links: list[str] = []
        self.jsonld_parts: list[list[str]] = []
        self.active_jsonld: list[str] | None = None
        self._html_lang: str | None = None

    @property
    def html_lang(self) -> str | None:
        return self._html_lang

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_map = {key.lower(): (value or "") for key, value in attrs}
        tag = tag.lower()
        if tag == "html" and attrs_map.get("lang"):
            self._html_lang = attrs_map["lang"].strip()
        if tag == "title":
            self.title_count += 1
            self.title_depth += 1
            self.active_title = []
            self.title_values.append(self.active_title)
        if tag == "meta":
            name = (attrs_map.get("name") or attrs_map.get("property") or "").strip().lower()
            if name:
                self.meta[name].append(attrs_map.get("content", "").strip())
        if tag == "base" and attrs_map.get("href"):
            self.base_hrefs.append(attrs_map["href"].strip())
        if tag == "link":
            rel = {part.lower() for part in attrs_map.get("rel", "").split()}
            if "canonical" in rel:
                self.canonicals.append(attrs_map.get("href", "").strip())
            if attrs_map.get("href"):
                self.links.append(attrs_map["href"].strip())
        if tag == "a" and attrs_map.get("href"):
            self.links.append(attrs_map["href"].strip())
        if tag == "script" and attrs_map.get("type", "").split(";", 1)[0].strip().lower() == "application/ld+json":
            self.active_jsonld = []
            self.jsonld_parts.append(self.active_jsonld)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title" and self.title_depth:
            self.title_depth -= 1
            self.active_title = None
        if tag == "script" and self.active_jsonld is not None:
            self.active_jsonld = None

    def handle_data(self, data: str) -> None:
        if self.title_depth:
            if self.active_title is not None:
                self.active_title.append(data)
        if self.active_jsonld is not None:
            self.active_jsonld.append(data)

    def titles(self) -> list[str]:
        return [compact("".join(parts)) for parts in self.title_values]


def finding(
    rule: str,
    path: str,
    category: str,
    severity: str,
    classification: str,
    evidence: str,
    recommendation: str,
) -> dict[str, str]:
    return {
        "id": f"{rule}:{path}",
        "category": category,
        "severity": severity,
        "classification": classification,
        "evidence": evidence,
        "affected": path,
        "impact": IMPACT_BY_CATEGORY.get(category, "Impact depends on route intent and deployment behavior; neither was fully measured."),
        "cause": "The artifact-level condition is observed; its application or deployment cause is not established by this check.",
        "recommendation": recommendation,
        "validation": "Rebuild and rerun this local check, then verify deployed response/rendering or search-engine behavior when relevant.",
        "references": [REFERENCE_BY_CATEGORY[category]] if category in REFERENCE_BY_CATEGORY else [],
    }


def normalize_base_url(value: str | None) -> str | None:
    if not value:
        return None
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
        raise ValueError("--base-url must be an absolute http(s) URL without credentials")
    if parts.query or parts.fragment:
        raise ValueError("--base-url must not contain a query or fragment")
    try:
        parts.port
    except ValueError as exc:
        raise ValueError("--base-url contains an invalid port") from exc
    return value.rstrip("/") + "/"


def origin_key(parts: Any) -> tuple[str, str, int | None]:
    scheme = parts.scheme.lower()
    hostname = (parts.hostname or "").lower()
    port = parts.port
    if port is None:
        port = {"http": 80, "https": 443}.get(scheme)
    return scheme, hostname, port


def canonical_identity(value: str) -> str:
    try:
        parts = urlsplit(value)
        scheme, hostname, port = origin_key(parts)
        path = parts.path or "/"
        authority = hostname if port == {"http": 80, "https": 443}.get(scheme) else f"{hostname}:{port}"
        return f"{scheme}://{authority}{path}?{parts.query}#{parts.fragment}"
    except ValueError:
        return value


def safe_urljoin(base: str, value: str) -> str:
    try:
        return urljoin(base, value)
    except ValueError:
        return value


def analyze_page(
    path: Path,
    root: Path,
    base_url: str | None,
    assume_public: bool,
) -> tuple[dict[str, Any] | None, list[dict[str, str]], str | None]:
    relative = safe_relative(path, root)
    findings: list[dict[str, str]] = []
    try:
        if path.stat().st_size > MAX_HTML_BYTES:
            return None, findings, f"Skipped oversized HTML file: {relative} (limit {MAX_HTML_BYTES} bytes)."
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig", errors="replace")
        parser = PageParser()
        parser.feed(text)
        parser.close()
    except (OSError, UnicodeError, ValueError) as exc:
        return None, findings, f"Could not inspect {relative}: {type(exc).__name__}."

    page_url = file_url(relative, base_url)
    titles = parser.titles()
    title = titles[0] if titles else ""
    if not title:
        classification = "confirmed" if assume_public else "potential"
        severity = "high" if assume_public else "medium"
        findings.append(finding(
            "MISSING_TITLE", relative, "metadata", severity, classification,
            "No non-empty title text was found in the supplied HTML.",
            "Add a concise title that describes this page if it is intended for public search.",
        ))
    if parser.title_count > 1:
        findings.append(finding(
            "MULTIPLE_TITLES", relative, "metadata", "medium", "confirmed",
            f"The HTML contains {parser.title_count} title elements.",
            "Render one intentional title element for the route and verify the final HTML.",
        ))

    descriptions = [compact(value) for value in parser.meta.get("description", []) if compact(value)]
    if len(parser.meta.get("description", [])) > 1:
        findings.append(finding(
            "MULTIPLE_DESCRIPTIONS", relative, "metadata", "low", "confirmed",
            f"The HTML contains {len(parser.meta['description'])} meta description elements.",
            "Keep a single intentional description when the page benefits from one.",
        ))

    canonical_values: list[str] = []
    if parser.base_hrefs:
        canonical_base = safe_urljoin(page_url, parser.base_hrefs[0])
    else:
        canonical_base = page_url
    for value in parser.canonicals:
        canonical_values.append(safe_urljoin(canonical_base, value) if value else "")
    nonempty_canonicals = [value for value in canonical_values if value]
    if len(nonempty_canonicals) != len(canonical_values):
        findings.append(finding(
            "EMPTY_CANONICAL", relative, "indexability", "medium", "confirmed",
            "At least one canonical link element has an empty href.",
            "Remove the empty element or supply the intended canonical URL.",
        ))
    if len(parser.canonicals) > 1:
        normalized = {canonical_identity(value) for value in nonempty_canonicals}
        severity = "high" if len(normalized) > 1 or len(nonempty_canonicals) < len(canonical_values) else "medium"
        findings.append(finding(
            "MULTIPLE_CANONICALS", relative, "indexability", severity, "confirmed",
            f"The HTML contains {len(parser.canonicals)} canonical link elements.",
            "Emit one deliberate canonical and align it with redirects, internal links, and sitemap policy.",
        ))
    for canonical in nonempty_canonicals:
        try:
            parts = urlsplit(canonical)
        except ValueError:
            findings.append(finding(
                "INVALID_CANONICAL", relative, "indexability", "medium", "confirmed",
                "A canonical value is malformed and cannot be parsed as a URL.",
                "Use a valid canonical URL for the intended equivalent page.",
            ))
            break
        if not base_url and parts.scheme not in {"http", "https"}:
            # Relative canonical references cannot be resolved without the deployed page URL.
            continue
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            findings.append(finding(
                "INVALID_CANONICAL", relative, "indexability", "medium", "confirmed",
                "A canonical value does not resolve to an absolute HTTP(S) URL.",
                "Use a valid canonical URL for the intended equivalent page.",
            ))
            break
        try:
            cross_origin = bool(base_url and origin_key(parts) != origin_key(urlsplit(base_url)))
        except ValueError:
            findings.append(finding(
                "INVALID_CANONICAL", relative, "indexability", "medium", "confirmed",
                "A canonical value contains an invalid port.",
                "Use a valid canonical URL for the intended equivalent page.",
            ))
            break
        if cross_origin:
            findings.append(finding(
                "CROSS_HOST_CANONICAL", relative, "indexability", "high", "potential",
                "The canonical host differs from the supplied --base-url host.",
                "Confirm that the cross-host canonical is intentional and targets equivalent, accessible content.",
            ))
            break

    robots_values: list[str] = []
    for name in ("robots", "googlebot", "bingbot"):
        robots_values.extend(parser.meta.get(name, []))
    if any(re.search(r"(?:^|[,\s])(?:noindex|none)(?:$|[,\s])", value, re.IGNORECASE) for value in robots_values):
        classification = "confirmed" if assume_public else "potential"
        severity = "high" if assume_public else "medium"
        findings.append(finding(
            "NOINDEX_DIRECTIVE", relative, "indexability", severity, classification,
            "An HTML robots directive contains noindex or none; intended indexability was "
            + ("assumed public by the caller." if assume_public else "not supplied."),
            "If this route should appear in search, remove the unintended directive and allow crawlers to fetch the page.",
        ))

    for index, block in enumerate(parser.jsonld_parts, start=1):
        try:
            value = json.loads("".join(block))
            if not isinstance(value, (dict, list)):
                raise ValueError("JSON-LD top level must be an object or array")
        except (json.JSONDecodeError, ValueError, RecursionError) as exc:
            findings.append(finding(
                f"INVALID_JSONLD_{index}", relative, "structured-data", "medium", "confirmed",
                f"JSON-LD block {index} is not parseable JSON ({type(exc).__name__}).",
                "Correct the JSON syntax, then validate vocabulary, visible-content consistency, and search-feature eligibility separately.",
            ))

    facts = {
        "path": relative,
        "url": page_url,
        "title_count": parser.title_count,
        "title_nonempty": bool(title),
        "title_fingerprint": hashlib.sha256(title.casefold().encode("utf-8")).hexdigest()[:12] if title else None,
        "description_count": len(parser.meta.get("description", [])),
        "canonical_count": len(parser.canonicals),
        "robots_directives_observed": len(robots_values),
        "jsonld_blocks": len(parser.jsonld_parts),
        "html_lang_present": bool(parser.html_lang),
        "internal_link_candidates": len(parser.links),
    }
    return {"facts": facts, "links": parser.links, "canonical_base": canonical_base}, findings, None


def duplicate_findings(
    page_results: list[dict[str, Any]],
) -> list[dict[str, str]]:
    groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    for result in page_results:
        facts = result["facts"]
        if facts["title_fingerprint"]:
            groups[("title", facts["title_fingerprint"])].append(facts["path"])
    findings: list[dict[str, str]] = []
    for (kind, fingerprint), paths in groups.items():
        if len(paths) < 2:
            continue
        for path in paths:
            findings.append(finding(
                "DUPLICATE_TITLE", path, "metadata", "medium", "potential",
                f"{len(paths)} scanned HTML files share the same normalized title fingerprint ({fingerprint}).",
                "Review whether these routes represent distinct pages and give distinct public pages descriptive titles.",
            ))
    return findings


def local_target_exists(target_path: str, root: Path) -> bool | None:
    decoded = unquote(target_path)
    if "\\" in decoded or "\x00" in decoded:
        return None
    relative_path = decoded.lstrip("/")
    candidates = [root / relative_path]
    if not relative_path or decoded.endswith("/"):
        candidates.insert(0, root / relative_path / "index.html")
    elif not Path(relative_path).suffix:
        candidates.extend((root / (relative_path + ".html"), root / relative_path / "index.html"))
    for candidate in candidates:
        try:
            resolved = candidate.resolve(strict=False)
            if not resolved.is_relative_to(root.resolve()):
                continue
            if resolved.is_file():
                return True
        except OSError:
            continue
    return False


def check_local_links(page_results: list[dict[str, Any]], root: Path, base_url: str | None) -> list[dict[str, str]]:
    if not base_url:
        raise ValueError("--check-local-links requires --base-url so same-origin links can be identified")
    origin = urlsplit(base_url)
    base_prefix = origin.path.rstrip("/")
    findings: list[dict[str, str]] = []
    for result in page_results:
        facts = result["facts"]
        missing = 0
        for raw_href in result["links"]:
            if not raw_href or raw_href.startswith("#"):
                continue
            try:
                target = urlsplit(safe_urljoin(result["canonical_base"], raw_href))
            except ValueError:
                continue
            if target.scheme not in {"http", "https"} or target.hostname is None:
                continue
            try:
                same_origin = origin_key(target) == origin_key(origin)
            except ValueError:
                continue
            if not same_origin:
                continue
            if base_prefix:
                if target.path != base_prefix and not target.path.startswith(base_prefix + "/"):
                    continue
                local_path = target.path[len(base_prefix):] or "/"
            else:
                local_path = target.path
            exists = local_target_exists(local_path, root)
            if exists is False:
                missing += 1
        if missing:
            findings.append(finding(
                "BROKEN_LOCAL_LINK", facts["path"], "crawlability", "medium", "potential",
                f"{missing} same-origin link target(s) did not map to a file or directory index in the supplied artifact.",
                "Verify the deployed route and build mapping; client-side routes may not correspond to individual files.",
            ))
    return findings


def inspect_robots(path: Path, root: Path, assume_public: bool) -> tuple[dict[str, Any] | None, list[dict[str, str]], str | None]:
    if not path.exists():
        return None, [], None
    relative = safe_relative(path, root)
    try:
        if not path.resolve().is_relative_to(root.resolve()):
            return None, [], "Skipped robots.txt because it resolves outside the supplied root."
    except OSError:
        return None, [], "Skipped robots.txt because its path could not be resolved safely."
    try:
        if path.stat().st_size > 1024 * 1024:
            return None, [], f"Skipped oversized robots.txt: {relative} (limit 1048576 bytes)."
        content = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        return None, [], f"Could not inspect {relative}: {type(exc).__name__}."
    group_agents: list[str] = []
    group_directives: list[tuple[str, str]] = []
    groups: list[dict[str, Any]] = []
    sitemap_lines: list[str] = []
    for raw_line in content.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key_lower = key.lower()
        if key_lower == "sitemap":
            sitemap_lines.append(value)
        elif key_lower == "user-agent":
            if group_directives:
                groups.append({"agents": group_agents, "directives": group_directives})
                group_agents, group_directives = [], []
            group_agents.append(value.lower())
        elif key_lower in {"allow", "disallow"} and group_agents:
            group_directives.append((key_lower, value))
    if group_agents or group_directives:
        groups.append({"agents": group_agents, "directives": group_directives})

    findings: list[dict[str, str]] = []
    for group in groups:
        disallows_root = any(key == "disallow" and value == "/" for key, value in group["directives"])
        allows_root = any(key == "allow" and value == "/" for key, value in group["directives"])
        if "*" in group["agents"] and disallows_root and not allows_root:
            findings.append(finding(
                "ROBOTS_GLOBAL_BLOCK", relative, "crawlability", "high", "potential",
                "A wildcard user-agent group contains an exact `Disallow: /` without an exact `Allow: /`; crawler-specific groups and path-specific precedence were not evaluated.",
                "If public search crawling is intended, review the production robots policy and release configuration.",
            ))
    facts = {"path": relative, "groups": len(groups), "sitemap_declarations": len(sitemap_lines)}
    return facts, findings, None


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def inspect_sitemap(path: Path, root: Path, base_url: str | None) -> tuple[dict[str, Any] | None, list[dict[str, str]], str | None]:
    relative = safe_relative(path, root)
    findings: list[dict[str, str]] = []
    try:
        size = path.stat().st_size
        if size > MAX_SITEMAP_BYTES:
            return None, findings, f"Skipped oversized XML file: {relative} (limit {MAX_SITEMAP_BYTES} bytes)."
        raw = path.read_bytes()
    except OSError as exc:
        return None, findings, f"Could not inspect {relative}: {type(exc).__name__}."
    if re.search(br"<!\s*(?:DOCTYPE|ENTITY)\b", raw, re.IGNORECASE):
        findings.append(finding(
            "SITEMAP_DTD_ENTITY", relative, "sitemaps", "medium", "confirmed",
            "The XML contains a DTD or entity declaration and was not parsed.",
            "Remove the declaration; sitemap files do not need a DTD or custom entities.",
        ))
        return {"path": relative, "parsed": False, "url_count": 0}, findings, None
    try:
        text = raw.decode("utf-8-sig")
        root_element = ET.fromstring(text)
    except (UnicodeDecodeError, ET.ParseError, RecursionError) as exc:
        findings.append(finding(
            "INVALID_SITEMAP_XML", relative, "sitemaps", "high", "confirmed",
            f"The local XML file is not parseable UTF-8 XML ({type(exc).__name__}).",
            "Correct the sitemap XML and verify its deployed response and content type.",
        ))
        return {"path": relative, "parsed": False, "url_count": 0}, findings, None

    root_type = local_name(root_element.tag)
    if root_type not in {"urlset", "sitemapindex"}:
        return None, [], None
    namespace = root_element.tag[1:].split("}", 1)[0] if root_element.tag.startswith("{") else ""
    if namespace != SITEMAP_NS:
        findings.append(finding(
            "SITEMAP_NAMESPACE", relative, "sitemaps", "medium", "confirmed",
            "The sitemap root does not use the Sitemaps protocol namespace.",
            "Use the Sitemaps namespace on the `urlset` or `sitemapindex` root.",
        ))

    entry_tag = "url" if root_type == "urlset" else "sitemap"
    locs: list[str] = []
    for entry in root_element:
        if local_name(entry.tag) != entry_tag:
            continue
        loc = next((child.text or "" for child in entry if local_name(child.tag) == "loc"), "").strip()
        if not loc:
            findings.append(finding(
                "SITEMAP_MISSING_LOC", relative, "sitemaps", "high", "confirmed",
                f"A {entry_tag} entry has no non-empty loc element.",
                "Provide one absolute URL in each sitemap entry.",
            ))
            continue
        locs.append(loc)
        try:
            parsed = urlsplit(loc)
            parsed.port
        except ValueError:
            findings.append(finding(
                "SITEMAP_INVALID_LOC", relative, "sitemaps", "high", "confirmed",
                "A sitemap loc value is malformed and cannot be parsed as a URL.",
                "Use an absolute public URL with the intended host and no embedded credentials.",
            ))
            continue
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            findings.append(finding(
                "SITEMAP_INVALID_LOC", relative, "sitemaps", "high", "confirmed",
                "A sitemap loc value is not a credential-free absolute HTTP(S) URL.",
                "Use an absolute public URL with the intended host and no embedded credentials.",
            ))
        if len(loc) > 2048:
            findings.append(finding(
                "SITEMAP_LONG_LOC", relative, "sitemaps", "low", "confirmed",
                "A sitemap loc value exceeds the protocol's 2,048-character limit.",
                "Use a stable, shorter URL where possible.",
            ))
        if base_url and parsed.hostname and parsed.hostname.lower() != urlsplit(base_url).hostname.lower():
            findings.append(finding(
                "SITEMAP_CROSS_HOST", relative, "sitemaps", "low", "potential",
                "A sitemap loc host differs from the supplied --base-url host.",
                "Confirm search-engine ownership and sitemap scope for the listed host.",
            ))
    if len(locs) > MAX_URLS_PER_SITEMAP:
        findings.append(finding(
            "SITEMAP_URL_LIMIT", relative, "sitemaps", "high", "confirmed",
            f"The XML contains {len(locs)} loc elements; the protocol limit is {MAX_URLS_PER_SITEMAP} per sitemap file.",
            "Split the URL set into multiple sitemap files and reference them from an index.",
        ))
    duplicates = len(locs) - len(set(locs))
    if duplicates:
        findings.append(finding(
            "SITEMAP_DUPLICATE_LOC", relative, "sitemaps", "low", "confirmed",
            f"The sitemap contains {duplicates} duplicate loc value(s).",
            "Remove duplicate entries and keep the sitemap URL set intentionally unique.",
        ))
    return {"path": relative, "parsed": True, "kind": root_type, "url_count": len(locs)}, findings, None


def render_text(report: dict[str, Any]) -> str:
    lines = [f"Static technical SEO scan: {report['pages_scanned']} HTML page(s), {len(report['findings'])} finding(s)."]
    for item in report["findings"]:
        lines.append(f"[{item['severity'].upper()}] {item['id']} ({item['classification']}): {item['evidence']}")
    if report["limitations"]:
        lines.append("Limitations:")
        lines.extend(f"- {item}" for item in report["limitations"])
    return "\n".join(lines)


def deduplicate_findings(items: list[dict[str, str]]) -> list[dict[str, str]]:
    unique: dict[str, dict[str, str]] = {}
    counts: dict[str, int] = defaultdict(int)
    for item in items:
        if item["id"] not in unique:
            unique[item["id"]] = dict(item)
        counts[item["id"]] += 1
    for key, count in counts.items():
        if count > 1:
            unique[key]["evidence"] += f" ({count} observations were combined.)"
    return list(unique.values())


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory containing local built HTML and optional robots.txt/XML sitemaps")
    parser.add_argument("--base-url", help="Public origin or path prefix, e.g. https://example.com")
    parser.add_argument("--assume-public", action="store_true", help="Treat scanned HTML as intended for public search when classifying missing title/noindex")
    parser.add_argument("--check-local-links", action="store_true", help="Check same-origin href targets against static files; requires --base-url")
    parser.add_argument("--max-pages", type=int, default=5000, help="Maximum HTML files to inspect (default: 5000; max: 50000)")
    parser.add_argument("--fail-on", choices=("none", "critical", "high", "medium", "low", "info"), default="none", help="Return exit code 1 if any finding at or above this severity exists")
    parser.add_argument("--format", choices=("json", "text"), default="json", help="Output format (default: json)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        base_url = normalize_base_url(args.base_url)
        if args.max_pages < 1 or args.max_pages > 50_000:
            raise ValueError("--max-pages must be between 1 and 50000")
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("root must be a directory")
        if args.check_local_links and not base_url:
            raise ValueError("--check-local-links requires --base-url")
    except (OSError, ValueError) as exc:
        error = {"tool": "technical-seo-static-audit", "error": str(exc)}
        print(json.dumps(error, ensure_ascii=False) if args.format == "json" else f"Error: {exc}")
        return 2

    findings: list[dict[str, str]] = []
    limitations = [
        "Local artifact scan only; no network requests, HTTP status/redirect checks, JavaScript rendering, crawler indexation data, or field performance measurements were performed.",
        "Metadata and robots observations require page-intent context; --assume-public is an explicit caller assumption, not a discovered fact.",
        "JSON-LD validation checks JSON syntax only, not Schema.org vocabulary, visible-content consistency, or rich-result eligibility.",
    ]
    candidates = sorted(
        (path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in {".html", ".htm"}),
        key=lambda item: item.as_posix().casefold(),
    )
    html_paths: list[Path] = []
    skipped_symlinks = 0
    for path in candidates:
        try:
            if not path.resolve().is_relative_to(root):
                skipped_symlinks += 1
                continue
        except OSError:
            skipped_symlinks += 1
            continue
        html_paths.append(path)
    incomplete_scan = len(html_paths) > args.max_pages
    html_paths = html_paths[: args.max_pages]
    if incomplete_scan:
        limitations.append(f"HTML file limit reached: inspected {args.max_pages} of {len(candidates)} discovered HTML files.")
    if skipped_symlinks:
        limitations.append(f"Skipped {skipped_symlinks} HTML symlink(s) resolving outside the supplied root.")
    if not html_paths:
        limitations.append("No local HTML files were found under the supplied root.")

    pages: list[dict[str, Any]] = []
    page_skips: list[str] = []
    for path in html_paths:
        result, page_findings, skip = analyze_page(path, root, base_url, args.assume_public)
        findings.extend(page_findings)
        if result:
            pages.append(result)
        if skip:
            page_skips.append(skip)
    findings.extend(duplicate_findings(pages))
    if args.check_local_links:
        findings.extend(check_local_links(pages, root, base_url))
        limitations.append("Local link mapping is file-based and cannot prove that server-side or client-side application routes exist.")

    robots, robots_findings, robots_skip = inspect_robots(root / "robots.txt", root, args.assume_public)
    findings.extend(robots_findings)
    if robots_skip:
        page_skips.append(robots_skip)
    if robots is None and not robots_skip:
        limitations.append("No local robots.txt was found under the supplied root; this does not prove a live robots.txt is absent.")
    sitemap_summaries: list[dict[str, Any]] = []
    xml_paths = sorted(root.rglob("*.xml"), key=lambda item: item.as_posix().casefold())
    for path in xml_paths:
        try:
            if not path.resolve().is_relative_to(root):
                continue
        except OSError:
            continue
        summary, sitemap_findings, skip = inspect_sitemap(path, root, base_url)
        findings.extend(sitemap_findings)
        if summary:
            sitemap_summaries.append(summary)
        if skip:
            page_skips.append(skip)
    if not sitemap_summaries and not any("XML file" in item for item in page_skips):
        limitations.append("No local sitemap XML file was recognized under the supplied root; this does not prove a live sitemap is absent.")
    if any(item.get("kind") == "sitemapindex" for item in sitemap_summaries):
        limitations.append("Sitemap index children were not fetched or recursively validated.")
    if any(path.suffix.lower() == ".gz" for path in root.rglob("*.gz")):
        limitations.append("Compressed sitemap files are not inspected by this helper.")

    if page_skips:
        limitations.extend(page_skips)
    findings = deduplicate_findings(findings)
    report: dict[str, Any] = {
        "schema_version": "1.0",
        "tool": "technical-seo-static-audit",
        "tool_version": TOOL_VERSION,
        "scope": {"root": str(root), "base_url": base_url, "assume_public": args.assume_public},
        "capabilities": {"network": False, "browser_rendering": False, "search_console": False, "field_metrics": False},
        "pages_scanned": len(pages),
        "robots": robots,
        "sitemaps": sitemap_summaries,
        "page_facts": [page["facts"] for page in pages],
        "findings": sorted(findings, key=lambda item: (SEVERITY_RANK[item["severity"]], item["id"])),
        "limitations": limitations,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.format == "json" else render_text(report))
    if args.fail_on != "none":
        threshold = SEVERITY_RANK[args.fail_on]
        if any(SEVERITY_RANK[item["severity"]] <= threshold for item in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
