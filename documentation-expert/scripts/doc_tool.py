#!/usr/bin/env python3
"""Local, dependency-light documentation inventory and validation tools."""

from __future__ import annotations

import argparse
import ast
import hashlib
import html
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import unquote, urlsplit

VERSION = 1
DOC_SUFFIXES = {".md", ".markdown", ".mdx", ".rst", ".adoc", ".txt"}
EXCLUDED_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build", "target", ".venv", "venv"}
LINK_RE = re.compile(r"(!?)\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(\S+)", re.M)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})([^\n]*)$", re.M)
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", re.M)
INLINE_CODE_RE = re.compile(r"`([^`]+)`")
CODE_PATH_RE = re.compile(r"(?<![\w.-])([\w./-]+\.(?:py|pyi|js|jsx|ts|tsx|rs|go|java|kt|json|ya?ml|toml|sql|sh|bash|md|mdx|proto|graphql))\b")
SOURCE_REFERENCE_SUFFIXES = {".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".rs", ".go", ".java", ".kt", ".json", ".yaml", ".yml", ".toml", ".sql", ".sh", ".bash", ".proto", ".graphql"}
ROUTE_RE = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE|OPTIONS|HEAD)\s+(/[^\s`\"'<>]*)", re.I)
ENV_RE = re.compile(r"(?:process\.env\.([A-Z][A-Z0-9_]*)|os\.environ(?:\.get)?\s*\(\s*[\"']([A-Z][A-Z0-9_]*)[\"']|\$\{?([A-Z][A-Z0-9_]*)\}?|^\s*([A-Z][A-Z0-9_]*)\s*=)", re.M)
MODEL_RE = re.compile(r"\b(?:model|class|CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?)\s+([A-Z][A-Za-z0-9_]*)", re.I)
METHODS = {"get", "post", "put", "patch", "delete", "options", "head", "trace"}


class ToolError(Exception):
    """Expected user-facing validation or input error."""


def rel(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"cannot read JSON {path}: {exc}") from exc


def markdown_files(root: Path) -> list[Path]:
    if not root.exists() or not root.is_dir():
        raise ToolError(f"root directory does not exist: {root}")
    found = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in DOC_SUFFIXES:
            continue
        if any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts):
            continue
        try:
            path.resolve().relative_to(root.resolve())
        except ValueError:
            continue
        found.append(path)
    return sorted(found)


def contained_path(root: Path, value: str) -> Path | None:
    candidate = (root / unquote(value.lstrip("/"))).resolve()
    try:
        candidate.relative_to(root.resolve())
        return candidate
    except ValueError:
        return None


def resolve_document_reference(root: Path, document: Path, value: str) -> Path | None:
    """Resolve a source reference using repository-root and document-relative conventions."""
    value = unquote(value)
    path = Path(value)
    if path.is_absolute():
        candidates = [root / value.lstrip("/")]
    elif value.startswith(("./", "../")):
        candidates = [document.parent / path, root / path]
    else:
        candidates = [root / path, document.parent / path]
    contained: list[Path] = []
    for candidate in candidates:
        resolved = candidate.resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            continue
        contained.append(resolved)
        if resolved.exists():
            return resolved
    return contained[0] if contained else None


def code_references(root: Path, document: Path, text: str) -> list[str]:
    """Collect code references from prose and source-file links, excluding doc-link labels."""
    clean = strip_fences(text)
    prose = REF_DEF_RE.sub(" ", LINK_RE.sub(" ", clean))
    refs = set(CODE_PATH_RE.findall(prose))
    for link in extract_links(document, text):
        parts = urlsplit(link["target"])
        if parts.scheme or parts.netloc or not parts.path:
            continue
        if Path(unquote(parts.path)).suffix.lower() not in SOURCE_REFERENCE_SUFFIXES:
            continue
        target = resolve_document_reference(root, document, parts.path)
        if target is not None:
            refs.add(rel(root, target))
    return sorted(refs)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def strip_fences(text: str) -> str:
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            out.append("")
        elif in_fence:
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


def anchor_slug(title: str) -> str:
    title = re.sub(r"<[^>]*>", "", html.unescape(title)).strip().lower()
    title = title.replace("`", "")
    title = re.sub(r"[^\w\- ]", "", title, flags=re.UNICODE)
    return re.sub(r"\s+", "-", title.strip())


def headings_and_anchors(text: str) -> tuple[list[str], set[str]]:
    headings: list[str] = []
    anchors: set[str] = set()
    counts: Counter[str] = Counter()
    for m in HEADING_RE.finditer(strip_fences(text)):
        title = re.sub(r"\s+#+\s*$", "", m.group(2)).strip()
        headings.append(title)
        base = anchor_slug(title)
        n = counts[base]
        counts[base] += 1
        anchors.add(base if n == 0 else f"{base}-{n}")
    for anchor in re.findall(r"<a\s+(?:id|name)=[\"']([^\"']+)", text, re.I):
        anchors.add(anchor)
    return headings, anchors


def extract_links(path: Path, text: str) -> list[dict[str, Any]]:
    links: list[dict[str, Any]] = []
    clean = strip_fences(text)
    for m in LINK_RE.finditer(clean):
        target = m.group(2).strip("<>")
        links.append({"target": html.unescape(target), "image": bool(m.group(1)), "line": clean.count("\n", 0, m.start()) + 1})
    for m in REF_DEF_RE.finditer(clean):
        links.append({"target": html.unescape(m.group(2).strip("<>")), "image": False, "line": clean.count("\n", 0, m.start()) + 1, "reference_definition": True})
    return links


def inline_code_values(text: str) -> list[str]:
    return INLINE_CODE_RE.findall(text)


def guess_document_type(path: Path, title: str, text: str) -> str:
    """Return a searchable type candidate based on path/title words only."""
    haystack = f"{path.as_posix()} {title}".lower().replace("_", "-")
    rules = [
        (r"(^|[/ -])readme([./ -]|$)", "readme"),
        (r"adr|decision-record", "decision_record"),
        (r"rfc|proposal", "proposal"),
        (r"runbook|playbook|incident", "operations"),
        (r"troubleshoot|debug", "troubleshooting"),
        (r"migration|upgrade", "migration_guide"),
        (r"changelog", "changelog"),
        (r"release[- ]notes?", "release_notes"),
        (r"tutorial", "tutorial"),
        (r"how[- ]to", "how_to"),
        (r"onboard|getting[- ]started", "onboarding"),
        (r"security|threat", "security"),
        (r"api|openapi|asyncapi", "api_reference"),
        (r"schema|contract", "schema_or_contract"),
        (r"config|settings", "configuration"),
        (r"architecture|design", "architecture"),
        (r"reference|reference", "reference"),
    ]
    for pattern, label in rules:
        if re.search(pattern, haystack):
            return label
    return "unclassified"


def inventory(root: Path) -> dict[str, Any]:
    docs = markdown_files(root)
    records: dict[str, dict[str, Any]] = {}
    incoming: Counter[str] = Counter()
    title_groups: dict[str, list[str]] = defaultdict(list)
    content_groups: dict[str, list[str]] = defaultdict(list)
    for path in docs:
        text = read_text(path)
        headings, _ = headings_and_anchors(text)
        title = headings[0] if headings else path.stem
        relpath = rel(root, path)
        refs = code_references(root, path, text)
        links = extract_links(path, text)
        for item in links:
            raw = item["target"]
            parts = urlsplit(raw)
            if parts.scheme or raw.startswith("//") or not parts.path:
                continue
            dst = (path.parent / unquote(parts.path)).resolve() if not parts.path.startswith("/") else (root / unquote(parts.path.lstrip("/"))).resolve()
            try:
                dest_rel = dst.relative_to(root.resolve()).as_posix()
            except ValueError:
                continue
            if dst.suffix.lower() in DOC_SUFFIXES and dst.is_file():
                incoming[dest_rel] += 1
        generated = bool(re.search(r"generated (?:file|by)|auto[- ]generated|do not edit|this file is generated", text[:1500], re.I))
        normalized = re.sub(r"\W+", " ", title.lower()).strip()
        title_groups[normalized].append(relpath)
        normalized_text = re.sub(r"\W+", " ", text.lower()).strip()
        digest = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
        content_groups[digest].append(relpath)
        records[relpath] = {"path": relpath, "title": title, "document_type_candidate": guess_document_type(path, title, text), "type_is_heuristic": True, "headings": headings, "links": links, "code_references": refs, "generated_candidate": generated, "incoming_internal_links": 0}
    for name, row in records.items():
        row["incoming_internal_links"] = incoming[name]
        is_index = Path(name).name.lower() in {"readme.md", "index.md", "index.mdx"}
        row["orphan_candidate"] = incoming[name] == 0 and not is_index
    duplicates = []
    for kind, groups in (("same_title", title_groups), ("identical_normalized_content", content_groups)):
        for paths in groups.values():
            if len(paths) > 1:
                duplicates.append({"kind": kind, "paths": sorted(paths), "heuristic": True})
    findings = [{"status": "orphan_candidate", "document": row["path"], "heuristic": True} for row in records.values() if row["orphan_candidate"]]
    findings.extend({"status": "generated_candidate", "document": row["path"], "heuristic": True} for row in records.values() if row["generated_candidate"])
    findings.extend({"status": "possible_duplicate", **item} for item in duplicates)
    return {"tool": "inventory", "schema_version": VERSION, "root": str(root.resolve()), "documents": list(records.values()), "duplicate_candidates": duplicates, "findings": findings, "summary": {"documents": len(records), "orphan_candidates": sum(x["orphan_candidate"] for x in records.values()), "generated_candidates": sum(x["generated_candidate"] for x in records.values()), "duplicate_groups": len(duplicates)}}


def git_renames(root: Path, base: str, head: str) -> list[dict[str, str]]:
    try:
        run = subprocess.run(["git", "diff", "--name-status", "--find-renames", f"{base}..{head}"], cwd=root, text=True, capture_output=True, check=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ToolError(f"could not read Git rename information: {exc}") from exc
    renamed = []
    for line in run.stdout.splitlines():
        fields = line.split("\t")
        if fields and fields[0].startswith("R") and len(fields) == 3:
            renamed.append({"old_path": fields[1], "new_path": fields[2]})
    return renamed


def link_check(root: Path, renderer: str = "both", base: str | None = None, head: str | None = None) -> dict[str, Any]:
    if bool(base) != bool(head):
        raise ToolError("--base and --head must be supplied together")
    docs = markdown_files(root)
    findings: list[dict[str, Any]] = []
    external = 0
    renderer_counts: Counter[str] = Counter()
    moves = git_renames(root, base, head) if base and head else []
    moved_from = {x["old_path"]: x["new_path"] for x in moves}
    anchor_cache = {p.resolve(): headings_and_anchors(read_text(p))[1] for p in docs}
    for path in docs:
        text = read_text(path)
        clean = strip_fences(text)
        source_rel = rel(root, path)
        for link in extract_links(path, text):
            raw = link["target"]
            if raw.startswith("//") or urlsplit(raw).scheme:
                external += 1
                continue
            parts = urlsplit(raw)
            target_path = unquote(parts.path)
            if target_path.startswith("/"):
                candidate = (root / target_path.lstrip("/")).resolve()
            elif target_path:
                candidate = (path.parent / target_path).resolve()
            else:
                candidate = path.resolve()
            line = link["line"]
            try:
                candidate.relative_to(root.resolve())
            except ValueError:
                findings.append({"status": "outside_root", "source": source_rel, "line": line, "target": raw, "kind": "image" if link["image"] else "link"})
                continue
            if target_path:
                if candidate.is_dir():
                    choices = [candidate / x for x in ("README.md", "index.md", "index.mdx")]
                    candidate = next((c for c in choices if c.is_file()), candidate)
                if not candidate.exists():
                    findings.append({"status": "missing_image" if link["image"] else "missing_path", "source": source_rel, "line": line, "target": raw, "kind": "image" if link["image"] else "link"})
                    missing_rel = rel(root, candidate)
                    if missing_rel in moved_from:
                        findings.append({"status": "moved_target_candidate", "source": source_rel, "line": line, "target": raw, "old_path": missing_rel, "new_path": moved_from[missing_rel], "heuristic": True})
                    continue
                if link["image"] and not candidate.is_file():
                    findings.append({"status": "missing_image", "source": source_rel, "line": line, "target": raw, "kind": "image"})
                    continue
            fragment = unquote(parts.fragment)
            if fragment and candidate.suffix.lower() in DOC_SUFFIXES and candidate.resolve() in anchor_cache:
                if fragment not in anchor_cache[candidate.resolve()]:
                    findings.append({"status": "missing_anchor", "source": source_rel, "line": line, "target": raw, "anchor": fragment})
        if renderer in {"commonmark", "both"}:
            features = {
                "pipe_table_candidate": bool(re.search(r"(?m)^\s*\|.+\|\s*$\n\s*\|?\s*:?-{3,}", clean)),
                "task_list_candidate": bool(re.search(r"(?m)^\s*[-*+]\s+\[[ xX]\]", clean)),
                "strikethrough_candidate": "~~" in clean,
                "html_details_candidate": bool(re.search(r"(?i)<details\b|<summary\b", clean)),
                "admonition_candidate": bool(re.search(r"(?m)^\s*:::\s*(?:note|warning|tip)|^\s*!!!\s+\w+", clean)),
            }
            for feature, present in features.items():
                if present:
                    renderer_counts[feature] += 1
                    findings.append({"status": "renderer_review", "source": source_rel, "feature": feature, "supported_by": "GitHub Flavored Markdown or renderer extension; verify target parser", "heuristic": True})
    return {"tool": "links", "schema_version": VERSION, "root": str(root.resolve()), "base": base, "head": head, "renamed_targets": moves, "renderer_comparison": renderer, "findings": findings, "summary": {"documents": len(docs), "external_links_not_checked": external, "renamed_targets": len(moves), "finding_count": len(findings), "renderer_feature_documents": dict(renderer_counts)}}


def openapi_surfaces(path: Path) -> list[dict[str, Any]]:
    data = load_json(path)
    if not isinstance(data, dict) or not ("openapi" in data or "swagger" in data):
        raise ToolError(f"not a JSON OpenAPI document: {path}")
    if not isinstance(data.get("paths", {}), dict):
        raise ToolError(f"OpenAPI paths must be a JSON object: {path}")
    result = []
    for route, item in data.get("paths", {}).items():
        if not isinstance(item, dict):
            continue
        for method, operation in item.items():
            if method.lower() not in METHODS or not isinstance(operation, dict):
                continue
            ident = operation.get("operationId") or f"{method.upper()} {route}"
            result.append({"id": str(ident), "kind": "api_operation", "importance": "high", "source": str(path), "documents": [], "route": f"{method.upper()} {route}"})
    return result


def read_coverage_manifest(path: Path) -> dict[str, Any]:
    value = load_json(path)
    if not isinstance(value, dict) or value.get("schema_version") != 1 or not isinstance(value.get("surfaces"), list):
        raise ToolError("coverage manifest must have schema_version 1 and a surfaces array")
    allowed_importance = {"critical", "high", "medium", "low"}
    for index, surface in enumerate(value["surfaces"]):
        if not isinstance(surface, dict) or not isinstance(surface.get("id"), str) or not surface["id"].strip():
            raise ToolError(f"coverage surface {index} must have a non-empty id")
        if not isinstance(surface.get("kind"), str) or not isinstance(surface.get("importance"), str) or surface["importance"] not in allowed_importance:
            raise ToolError(f"coverage surface {surface['id']} needs kind and a valid importance")
        if not isinstance(surface.get("documents"), list) or not all(isinstance(x, str) for x in surface["documents"]):
            raise ToolError(f"coverage surface {surface['id']} documents must be an array of paths")
    return value


def read_documentation_map(path: Path) -> dict[str, Any]:
    value = load_json(path)
    if not isinstance(value, dict) or value.get("schema_version") != 1 or not isinstance(value.get("sources"), dict):
        raise ToolError("documentation map must have schema_version 1 and a sources object")
    for source, documents in value["sources"].items():
        if not isinstance(source, str) or not isinstance(documents, list) or not all(isinstance(x, str) for x in documents):
            raise ToolError("documentation map sources must map paths to arrays of document paths")
    return value


def coverage(root: Path, manifest: Path | None, openapis: list[Path]) -> dict[str, Any]:
    docs = markdown_files(root)
    surfaces: list[dict[str, Any]] = []
    if manifest:
        value = read_coverage_manifest(manifest)
        surfaces.extend(value["surfaces"])
    for spec in openapis:
        surfaces.extend(openapi_surfaces(spec))
    if not surfaces:
        raise ToolError("provide --manifest and/or one or more --openapi JSON files")
    contents = {rel(root, p): read_text(p).lower() for p in docs}
    findings = []
    for surface in surfaces:
        ident = str(surface.get("id", ""))
        importance = surface.get("importance", "medium")
        mapped = [str(p) for p in surface.get("documents", [])]
        existing = [p for p in mapped if (candidate := contained_path(root, p)) is not None and candidate.is_file()]
        missing_docs = [p for p in mapped if (candidate := contained_path(root, p)) is None or not candidate.is_file()]
        mentions = [p for p, body in contents.items() if ident.lower() and ident.lower() in body]
        if existing:
            status, basis = "explicitly_mapped_needs_content_review", "explicit manifest mapping"
        elif mentions:
            status, basis = "heuristic_mention_needs_review", "literal ID match"
        else:
            status, basis = "candidate_gap", "no explicit mapping or literal match"
        findings.append({"surface": ident, "kind": surface.get("kind", "unspecified"), "importance": importance, "source": surface.get("source"), "documents": existing, "missing_mapped_documents": missing_docs, "heuristic_mentions": mentions if not existing else [], "status": status, "basis": basis, "heuristic": status != "explicitly_mapped_needs_content_review"})
    return {"tool": "coverage", "schema_version": VERSION, "root": str(root.resolve()), "supported_structured_inputs": ["JSON coverage manifest schema v1", "JSON OpenAPI/Swagger paths"], "findings": findings, "summary": {"surfaces": len(findings), "candidate_gaps": sum(x["status"] == "candidate_gap" for x in findings), "explicitly_mapped": sum(x["status"] == "explicitly_mapped_needs_content_review" for x in findings), "heuristic_mentions": sum(x["status"] == "heuristic_mention_needs_review" for x in findings), "broken_mappings": sum(bool(x["missing_mapped_documents"]) for x in findings)}}


def _extract_envs(text: str) -> set[str]:
    out = set()
    for m in ENV_RE.finditer(text):
        out.update(x for x in m.groups() if x)
    return out


def drift(root: Path) -> dict[str, Any]:
    docs = markdown_files(root)
    code_files = [p for p in root.rglob("*") if p.is_file() and (p.suffix.lower() in {".py", ".js", ".jsx", ".ts", ".tsx", ".rs", ".go", ".java", ".kt", ".prisma", ".sql", ".toml", ".json", ".sh", ".yaml", ".yml"} or p.name.startswith(".env")) and not any(part in EXCLUDED_DIRS for part in p.relative_to(root).parts) and contained_path(root, p.relative_to(root).as_posix()) is not None]
    doc_texts = {p: strip_fences(read_text(p)) for p in docs}
    raw_doc_texts = {p: read_text(p) for p in docs}
    src_texts = {p: read_text(p) for p in code_files}
    source_routes = set()
    source_events: set[str] = set()
    source_config_keys: set[str] = set()
    schema_names: set[str] = set()
    package_versions: dict[str, str] = {}
    for p, body in src_texts.items():
        source_routes.update(f"{method.upper()} {path}" for method, path in ROUTE_RE.findall(body))
        source_routes.update(f"{m.group(1).upper()} {m.group(2)}" for m in re.finditer(r"\.(get|post|put|patch|delete|options|head)\s*\(\s*[\"']([^\"']+)", body, re.I))
        if p.suffix.lower() == ".json":
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                data = None
            if isinstance(data, dict):
                for route, operations in data.get("paths", {}).items():
                    if isinstance(operations, dict):
                        source_routes.update(f"{method.upper()} {route}" for method in operations if method.lower() in METHODS)
                if "asyncapi" in data:
                    channels = data.get("channels", {})
                    if isinstance(channels, dict):
                        source_events.update(str(name) for name in channels)
                    operations = data.get("operations", {})
                    if isinstance(operations, dict):
                        for operation in operations.values():
                            if isinstance(operation, dict) and operation.get("operationId"):
                                source_events.add(str(operation["operationId"]))
                if p.name == "package.json":
                    package_name = data.get("name")
                    if package_name and data.get("version"):
                        package_versions[str(package_name)] = str(data["version"])
                    for dep_group in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
                        for name, version in data.get(dep_group, {}).items() if isinstance(data.get(dep_group), dict) else []:
                            package_versions[str(name)] = str(version)
                if "$schema" in data or "schema" in p.name.lower():
                    for key in (data.get("$id"), data.get("title")):
                        if isinstance(key, str):
                            schema_names.add(key)
                    def collect_property_names(value: Any) -> None:
                        if isinstance(value, dict):
                            props = value.get("properties")
                            if isinstance(props, dict):
                                source_config_keys.update(str(k) for k in props)
                            for child in value.values():
                                collect_property_names(child)
                        elif isinstance(value, list):
                            for child in value:
                                collect_property_names(child)
                    collect_property_names(data)
    documented_routes = defaultdict(set)
    for p, body in doc_texts.items():
        for method, path in ROUTE_RE.findall(body):
            documented_routes[f"{method.upper()} {path}"].add(rel(root, p))
    source_envs = set()
    for body in src_texts.values():
        source_envs.update(_extract_envs(body))
    documented_envs: dict[str, set[str]] = defaultdict(set)
    for p, body in doc_texts.items():
        for key in _extract_envs(body):
            documented_envs[key].add(rel(root, p))
    source_models = set()
    for p, body in src_texts.items():
        if p.suffix.lower() in {".prisma", ".sql", ".py", ".ts", ".tsx", ".js", ".java", ".rs", ".go"}:
            source_models.update(m.group(1) for m in MODEL_RE.finditer(body))
    documented_models: dict[str, set[str]] = defaultdict(set)
    for p, body in doc_texts.items():
        for m in MODEL_RE.finditer(body):
            documented_models[m.group(1)].add(rel(root, p))
    findings = []
    for route, paths in documented_routes.items():
        if route not in source_routes:
            findings.append({"kind": "route", "value": route, "documents": sorted(paths), "status": "possible_stale_reference", "heuristic": True})
    for name, paths in documented_envs.items():
        if name not in source_envs:
            findings.append({"kind": "environment_variable", "value": name, "documents": sorted(paths), "status": "possible_stale_reference", "heuristic": True})
    for name, paths in documented_models.items():
        if name not in source_models:
            findings.append({"kind": "model_or_symbol", "value": name, "documents": sorted(paths), "status": "possible_stale_reference", "heuristic": True})
    documented_events: dict[str, set[str]] = defaultdict(set)
    documented_schema_names: dict[str, set[str]] = defaultdict(set)
    for p, body in doc_texts.items():
        for event in re.findall(r"\b(?:event|channel|topic)\s*[:=]\s*[`\"']?([\w./:-]+)", body, re.I):
            documented_events[event].add(rel(root, p))
        for schema_name in re.findall(r"\b(?:schema|contract)\s*[:=]\s*[`\"']?([\w./:-]+)", body, re.I):
            documented_schema_names[schema_name].add(rel(root, p))
    for event, paths in documented_events.items():
        if event not in source_events:
            findings.append({"kind": "event_or_channel", "value": event, "documents": sorted(paths), "status": "possible_stale_reference", "heuristic": True})
    for p, body in doc_texts.items():
        for ref in code_references(root, p, raw_doc_texts[p]):
            candidate = resolve_document_reference(root, p, ref)
            if candidate is None or not candidate.exists():
                findings.append({"kind": "file_or_schema_reference", "value": ref, "documents": [rel(root, p)], "status": "possible_stale_reference", "heuristic": True})
        config_key_matches = re.findall(
            r"\b(?i:configuration|config|setting)\s+(?:key\s+([A-Za-z][\w.-]+)|[`\"']([A-Za-z][\w.-]+)[`\"']|([A-Z][A-Z0-9_]{2,}))",
            body,
        )
        for match in config_key_matches:
            key = next(value for value in match if value)
            if key not in source_config_keys and key not in source_envs:
                findings.append({"kind": "configuration_key", "value": key, "documents": [rel(root, p)], "status": "possible_stale_reference", "heuristic": True})
    for schema_name, paths in documented_schema_names.items():
        if schema_name not in schema_names:
            findings.append({"kind": "schema_name", "value": schema_name, "documents": sorted(paths), "status": "possible_stale_reference", "heuristic": True})
    package_commands = set()
    for p in root.rglob("package.json"):
        if any(part in EXCLUDED_DIRS for part in p.relative_to(root).parts):
            continue
        try:
            package_commands.update(json.loads(read_text(p)).get("scripts", {}).keys())
        except (json.JSONDecodeError, AttributeError):
            continue
    for p, body in doc_texts.items():
        for command in re.findall(r"\bnpm\s+run\s+([\w:-]+)", body):
            if command not in package_commands:
                findings.append({"kind": "package_command", "value": f"npm run {command}", "documents": [rel(root, p)], "status": "possible_stale_reference", "heuristic": True})
        for package, cited_version in re.findall(r"([@\w./-]+)@([~^>=]*\d[\w.+-]*)", raw_doc_texts[p]):
            if package in package_versions:
                declared = package_versions[package].lstrip("^~>=")
                cited = cited_version.lstrip("^~>=")
                if declared != cited:
                    findings.append({"kind": "dependency_version", "value": f"{package}@{cited_version}", "declared_version": package_versions[package], "documents": [rel(root, p)], "status": "possible_version_mismatch", "heuristic": True})
    return {"tool": "drift", "schema_version": VERSION, "root": str(root.resolve()), "interpretation": "All findings are lexical candidates, not confirmed semantic drift.", "supported_sources": ["recognizable route declarations", "JSON OpenAPI paths", "process.env/os.environ and .env assignments", "package.json scripts and dependency versions", "Prisma/SQL/class model declarations", "JSON AsyncAPI channels and operation IDs", "JSON Schema properties, IDs, and titles", "explicit documented config-key labels", "code-like file/schema references"], "findings": findings, "summary": {"possible_drift_candidates": len(findings), "source_files_scanned": len(src_texts), "documents_scanned": len(docs), "source_routes_extracted": len(source_routes), "source_environment_names_extracted": len(source_envs), "source_model_names_extracted": len(source_models), "source_event_names_extracted": len(source_events), "source_config_keys_extracted": len(source_config_keys), "dependencies_and_package_versions_extracted": len(package_versions)}}


def git_changed(root: Path, base: str, head: str) -> list[str]:
    try:
        run = subprocess.run(["git", "diff", "--name-only", f"{base}..{head}"], cwd=root, text=True, capture_output=True, check=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ToolError(f"could not read git diff: {exc}") from exc
    return [line.strip() for line in run.stdout.splitlines() if line.strip()]


def impact(root: Path, changed_files: list[str], mapping_path: Path | None, base: str | None, head: str | None) -> dict[str, Any]:
    if base or head:
        if not base or not head:
            raise ToolError("--base and --head must be supplied together")
        changed_files += git_changed(root, base, head)
    normalized_changed = []
    for value in changed_files:
        path = Path(value)
        if path.is_absolute():
            normalized_changed.append(rel(root, path))
        else:
            normalized_changed.append(path.as_posix().removeprefix("./"))
    changed = sorted(set(normalized_changed))
    if not changed:
        raise ToolError("provide --changed-files or both --base and --head")
    explicit: dict[str, set[str]] = defaultdict(set)
    if mapping_path:
        value = read_documentation_map(mapping_path)
        for src, docs in value["sources"].items():
            for doc in docs:
                explicit[str(src)].add(str(doc))
    all_docs = {rel(root, p): read_text(p).lower() for p in markdown_files(root)}
    confirmed: dict[str, set[str]] = defaultdict(set)
    broken_map: list[dict[str, Any]] = []
    for source, documents in explicit.items():
        if source in changed:
            for doc in documents:
                if doc in all_docs:
                    confirmed[doc].add(source)
                else:
                    broken_map.append({"document": doc, "changed_source": source, "status": "broken_document_map", "heuristic": False})
    possible: dict[str, set[str]] = defaultdict(set)
    changed_stems = {Path(p).stem.lower().replace("_", "-") for p in changed}
    terms = {t for p in changed for t in re.split(r"[^A-Za-z0-9]+", Path(p).stem.lower()) if len(t) > 2}
    for doc, body in all_docs.items():
        if doc in confirmed:
            continue
        for source in changed:
            stem = Path(source).stem.lower().replace("_", "-")
            if stem and (stem in body or Path(doc).stem.lower() in stem or stem == Path(doc).stem.lower()):
                possible[doc].add(f"path_or_stem:{source}")
        matched = sorted(t for t in terms if re.search(rf"\b{re.escape(t)}\b", body))
        if matched:
            possible[doc].add("terms:" + ",".join(matched[:8]))
    confirmed_rows = [{"document": doc, "changed_sources": sorted(sources), "relationship": "explicit source map", "heuristic": False} for doc, sources in sorted(confirmed.items())]
    possible_rows = [{"document": doc, "signals": sorted(signals), "heuristic": True} for doc, signals in sorted(possible.items())]
    unaffected = [{"document": doc, "scope": "searched for explicit mappings and changed path/term signals", "heuristic": True} for doc in sorted(set(all_docs) - set(confirmed) - set(possible))]
    return {"tool": "impact", "schema_version": VERSION, "root": str(root.resolve()), "base": base, "head": head, "changed_files": changed, "confirmed_impacts": confirmed_rows, "possible_impacts": possible_rows, "reviewed_not_affected": unaffected, "findings": confirmed_rows + possible_rows + broken_map, "summary": {"changed_files": len(changed), "confirmed_relationships": len(confirmed_rows), "possible_candidates": len(possible_rows), "broken_mappings": len(broken_map), "reviewed_not_affected": len(unaffected)}}


def parse_fences(text: str) -> list[dict[str, Any]]:
    lines = text.splitlines()
    examples: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})(.*)$", lines[i])
        if not m:
            i += 1
            continue
        marker, info = m.group(1), m.group(2).strip()
        start = i + 1
        body = []
        i += 1
        while i < len(lines):
            if re.match(rf"^\s{{0,3}}{re.escape(marker[0])}{{{len(marker)},}}\s*$", lines[i]):
                break
            body.append(lines[i])
            i += 1
        lang_match = re.match(r"([\w+-]+)", info)
        language = lang_match.group(1).lower() if lang_match else ""
        effect_match = re.search(r"effect=([\w-]+)", info)
        effect = effect_match.group(1).lower() if effect_match else None
        for line in body[:3]:
            marker_match = re.search(r"docs-example:\s*effect=([\w-]+)", line, re.I)
            if marker_match:
                effect = marker_match.group(1).lower()
                break
        examples.append({"language": language, "info": info, "effect": effect or "unknown", "body": "\n".join(body), "start_line": start})
        i += 1
    return examples


def classify_example(example: dict[str, Any], timeout: float, execute_safe: bool, cwd: Path) -> dict[str, Any]:
    lang = example["language"]
    body = example["body"]
    status = "not_verifiable"
    method = "unsupported language"
    detail = None
    if len(body) > 20000:
        return {"language": lang or "unspecified", "effect": example["effect"], "status": "not_verifiable", "method": "input size limit", "detail": "example exceeds 20000 characters"}
    if lang in {"py", "python", "python3"}:
        try:
            ast.parse(body)
            status, method = "valid", "Python AST parse only; not executed"
        except (SyntaxError, ValueError, MemoryError, RecursionError) as exc:
            status, method, detail = "invalid", "Python AST parse", f"line {exc.lineno}: {exc.msg}"
    elif lang == "json":
        try:
            json.loads(body)
            status, method = "valid", "JSON parse"
        except json.JSONDecodeError as exc:
            status, method, detail = "invalid", "JSON parse", f"line {exc.lineno}, column {exc.colno}: {exc.msg}"
    elif lang in {"sh", "bash", "shell"}:
        bash = shutil.which("bash")
        if bash:
            try:
                result = subprocess.run([bash, "-n"], input=body, text=True, capture_output=True, timeout=timeout, cwd=cwd)
                status, method = ("valid" if result.returncode == 0 else "invalid"), "bash -n syntax check; not executed"
                detail = result.stderr.strip() or None
            except subprocess.TimeoutExpired:
                status, method, detail = "not_verifiable", "bash -n timeout", f"timeout after {timeout}s"
        else:
            method = "bash is unavailable; syntax not checked"
        if execute_safe and status == "valid" and example["effect"] == "none":
            run_state = run_allowlisted_shell(body, timeout, cwd)
            if run_state["status"] == "executed":
                status, method = "executed", "allowlisted shell command in temporary directory"
                detail = run_state.get("stdout")
            elif run_state["status"] == "rejected":
                detail = run_state["reason"]
                method += "; execution skipped"
    elif lang in {"yml", "yaml"}:
        try:
            import yaml  # type: ignore[import-not-found]

            yaml.safe_load(body)
            status, method = "valid", "PyYAML safe_load parse; not executed"
        except ImportError:
            method = "PyYAML unavailable; YAML not checked"
        except Exception as exc:  # parser versions expose several exception types
            status, method, detail = "invalid", "PyYAML safe_load parse", str(exc).splitlines()[0]
    return {"language": lang or "unspecified", "effect": example["effect"], "status": status, "method": method, "detail": detail}


def run_allowlisted_shell(body: str, timeout: float, cwd: Path) -> dict[str, Any]:
    allowed = {"echo", "printf", "pwd"}
    output: list[str] = []
    for number, raw in enumerate(body.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if re.search(r"[;&|<>$`\\]", line):
            return {"status": "rejected", "reason": f"line {number}: shell operators, expansion, and escapes are not allowed"}
        try:
            args = shlex.split(line, posix=True)
        except ValueError as exc:
            return {"status": "rejected", "reason": f"line {number}: {exc}"}
        if not args or args[0] not in allowed:
            return {"status": "rejected", "reason": f"line {number}: command is outside the safe allowlist"}
        if args[0] == "pwd" and len(args) > 1:
            return {"status": "rejected", "reason": f"line {number}: pwd accepts no options or arguments"}
        if args[0] == "printf" and (len(args) > 4 or not re.fullmatch(r"(?:%s|%d)", args[1] if len(args) > 1 else "")):
            return {"status": "rejected", "reason": f"line {number}: printf format/argument shape is not allowlisted"}
        executable = shutil.which(args[0], path=os.defpath)
        if not executable:
            return {"status": "rejected", "reason": f"line {number}: allowlisted command is unavailable"}
        try:
            result = subprocess.run([executable, *args[1:]], cwd=cwd, text=True, capture_output=True, timeout=timeout, env={"PATH": os.defpath, "HOME": str(cwd), "TMPDIR": str(cwd), "LANG": "C"})
        except subprocess.TimeoutExpired:
            return {"status": "rejected", "reason": f"line {number}: command timed out"}
        if result.returncode:
            return {"status": "rejected", "reason": f"line {number}: allowlisted command exited {result.returncode}"}
        output.append(result.stdout.rstrip("\n"))
    return {"status": "executed", "stdout": "\n".join(output)}


def validate_examples(root: Path, timeout: float, execute_safe: bool) -> dict[str, Any]:
    findings = []
    with tempfile.TemporaryDirectory(prefix="doc-example-") as tmp:
        work = Path(tmp)
        for path in markdown_files(root):
            for index, example in enumerate(parse_fences(read_text(path)), 1):
                result = classify_example(example, timeout, execute_safe, work)
                findings.append({"document": rel(root, path), "example": index, "line": example["start_line"], **result})
    return {"tool": "examples", "schema_version": VERSION, "root": str(root.resolve()), "execution_enabled": execute_safe, "findings": findings, "summary": {"examples": len(findings), "valid_or_executed": sum(x["status"] in {"valid", "executed"} for x in findings), "invalid": sum(x["status"] == "invalid" for x in findings), "not_verifiable": sum(x["status"] == "not_verifiable" for x in findings), "executed_safe_shell": sum(x["status"] == "executed" for x in findings)}}


def audit_terms(root: Path, glossary_path: Path) -> dict[str, Any]:
    glossary = load_json(glossary_path)
    if not isinstance(glossary, dict) or glossary.get("schema_version") != 1 or not isinstance(glossary.get("terms"), list):
        raise ToolError("glossary must have schema_version 1 and a terms array")
    findings = []
    seen: dict[str, str] = {}
    for item in glossary["terms"]:
        canonical = str(item.get("canonical", ""))
        if not canonical:
            continue
        case_sensitive = bool(item.get("case_sensitive", False))
        canon_key = canonical if case_sensitive else canonical.casefold()
        for term, category in [(x, "alias") for x in item.get("aliases", [])] + [(x, "deprecated") for x in item.get("deprecated", [])]:
            key = str(term) if case_sensitive else str(term).casefold()
            if key in seen and seen[key] != canonical:
                findings.append({"status": "glossary_collision", "term": term, "canonical_terms": [seen[key], canonical], "heuristic": False})
            seen[key] = canonical
            pattern = re.compile(rf"(?<!\w){re.escape(str(term))}(?!\w)", 0 if case_sensitive else re.I)
            for path in markdown_files(root):
                for number, line in enumerate(read_text(path).splitlines(), 1):
                    if pattern.search(line):
                        findings.append({"status": "term_usage", "category": category, "term": term, "canonical": canonical, "document": rel(root, path), "line": number, "heuristic": True})
        acronym = item.get("acronym")
        expansion = str(item.get("canonical", ""))
        if acronym and expansion:
            for path in markdown_files(root):
                lines = read_text(path).splitlines()
                first_acronym = next((i for i, line in enumerate(lines) if re.search(rf"\b{re.escape(str(acronym))}\b", line)), None)
                first_definition = next((i for i, line in enumerate(lines) if re.search(rf"\b{re.escape(expansion)}\s*\({re.escape(str(acronym))}\)", line, re.I)), None)
                if first_acronym is not None and (first_definition is None or first_acronym < first_definition):
                    findings.append({"status": "acronym_may_be_undefined", "acronym": acronym, "expected_expansion": expansion, "document": rel(root, path), "line": first_acronym + 1, "heuristic": True})
    return {"tool": "terms", "schema_version": VERSION, "root": str(root.resolve()), "glossary": str(glossary_path), "findings": findings, "summary": {"findings": len(findings), "deprecated_or_alias_uses": sum(x["status"] == "term_usage" for x in findings), "possible_undefined_acronyms": sum(x["status"] == "acronym_may_be_undefined" for x in findings), "glossary_collisions": sum(x["status"] == "glossary_collision" for x in findings)}}


def graph(root: Path, mapping_path: Path | None = None, manifest_path: Path | None = None) -> dict[str, Any]:
    docs = markdown_files(root)
    known = {p.resolve(): rel(root, p) for p in docs}
    edges: list[dict[str, str]] = []
    adjacency: dict[str, set[str]] = defaultdict(set)
    indegree: Counter[str] = Counter()
    source_kinds: dict[str, set[str]] = defaultdict(set)
    canonical_sources: set[str] = set()
    components: dict[str, dict[str, str]] = {}
    for path in docs:
        source = rel(root, path)
        text = read_text(path)
        for link in extract_links(path, text):
            parts = urlsplit(link["target"])
            if parts.scheme or parts.netloc or not parts.path:
                continue
            target = (root / unquote(parts.path.lstrip("/"))).resolve() if parts.path.startswith("/") else (path.parent / unquote(parts.path)).resolve()
            if target.is_dir():
                target = next((target / n for n in ("README.md", "index.md", "index.mdx") if (target / n).is_file()), target)
            if target.resolve() in known:
                dest = known[target.resolve()]
                adjacency[source].add(dest)
                indegree[dest] += 1
                edges.append({"from": source, "to": dest, "kind": "document_link"})
        for ref in code_references(root, path, text):
            source_path = resolve_document_reference(root, path, ref)
            if source_path is not None and source_path.exists() and source_path.suffix.lower() not in DOC_SUFFIXES:
                source_rel = rel(root, source_path)
                source_kinds[source_rel].add("code_reference")
                edges.append({"from": source, "to": source_rel, "kind": "code_reference"})
    if mapping_path:
        value = read_documentation_map(mapping_path)
        for source, mapped_docs in value["sources"].items():
            source = str(source)
            for doc in mapped_docs:
                doc = str(doc)
                if doc in {rel(root, p) for p in docs}:
                    source_kinds[source].add("source_map")
                    canonical_sources.add(source)
                    edges.append({"from": source, "to": doc, "kind": "source_of_document"})
                    indegree[doc] += 1
    if manifest_path:
        value = read_coverage_manifest(manifest_path)
        docs_set = {rel(root, p) for p in docs}
        for surface in value["surfaces"]:
            ident = str(surface.get("id", ""))
            if not ident:
                continue
            node_id = f"component:{ident}"
            components[node_id] = {"id": node_id, "name": ident, "kind": str(surface.get("kind", "unspecified"))}
            source = str(surface.get("source", ""))
            if source:
                source_kinds[source].add("manifest_source")
                canonical_sources.add(source)
                edges.append({"from": source, "to": node_id, "kind": "source_for_component"})
            for doc in surface.get("documents", []):
                doc = str(doc)
                if doc in docs_set:
                    edges.append({"from": node_id, "to": doc, "kind": "component_documented_by"})
                    indegree[doc] += 1
    cycles = []
    visited: set[str] = set()
    active: list[str] = []
    active_set: set[str] = set()
    def visit(node: str) -> None:
        if node in active_set:
            i = active.index(node)
            cycle = active[i:] + [node]
            if cycle not in cycles:
                cycles.append(cycle)
            return
        if node in visited:
            return
        visited.add(node)
        active.append(node)
        active_set.add(node)
        for dest in sorted(adjacency.get(node, set())):
            visit(dest)
        active.pop()
        active_set.remove(node)
    for node in sorted(known.values()):
        visit(node)
    nodes = [{"path": rel(root, p), "type": "document", "incoming_document_links": indegree[rel(root, p)], "orphan_candidate": indegree[rel(root, p)] == 0 and p.name.lower() not in {"readme.md", "index.md", "index.mdx"}} for p in docs]
    source_nodes = [{"path": name, "type": "source", "relationships": sorted(kinds), "canonical_source_candidate": name in canonical_sources} for name, kinds in sorted(source_kinds.items())]
    hubs = sorted(nodes, key=lambda x: (-x["incoming_document_links"], x["path"]))[:10]
    findings = [{"status": "orphan_candidate", "document": n["path"], "heuristic": True} for n in nodes if n["orphan_candidate"]]
    findings.extend({"status": "navigation_cycle", "path": cycle, "heuristic": True} for cycle in cycles)
    return {"tool": "graph", "schema_version": VERSION, "root": str(root.resolve()), "nodes": nodes, "source_nodes": source_nodes, "component_nodes": list(components.values()), "edges": edges, "navigation_cycles": cycles, "central_documents_by_inbound_links": hubs, "canonical_source_candidates": sorted(canonical_sources), "findings": findings, "summary": {"documents": len(nodes), "source_nodes": len(source_nodes), "component_nodes": len(components), "document_links": sum(e["kind"] == "document_link" for e in edges), "code_references": sum(e["kind"] == "code_reference" for e in edges), "mapped_relationships": sum(e["kind"] in {"source_of_document", "source_for_component", "component_documented_by"} for e in edges), "orphan_candidates": sum(n["orphan_candidate"] for n in nodes), "cycles": len(cycles)}}


def git_revision_exists(root: Path, revision: str) -> bool:
    if revision in {"HEAD", "WORKTREE", ""}:
        return True
    try:
        subprocess.run(["git", "cat-file", "-e", f"{revision}^{{commit}}"], cwd=root, check=True, capture_output=True, timeout=5)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def git_path_exists(root: Path, revision: str, path: str) -> bool:
    try:
        subprocess.run(["git", "cat-file", "-e", f"{revision}:{path}"], cwd=root, check=True, capture_output=True, timeout=5)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def validate_evidence(root: Path, evidence_path: Path) -> dict[str, Any]:
    data = load_json(evidence_path)
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("claims"), list):
        raise ToolError("evidence map must have schema_version 1 and a claims array")
    findings = []
    ids: set[str] = set()
    map_revision = str(data.get("repository_revision") or "")
    if map_revision and not git_revision_exists(root, map_revision):
        findings.append({"status": "missing_repository_revision", "revision": map_revision, "heuristic": False})
    for claim in data["claims"]:
        if not isinstance(claim, dict):
            findings.append({"status": "malformed_claim", "heuristic": False})
            continue
        ident = str(claim.get("id", ""))
        refs = claim.get("refs", [])
        if not ident or not str(claim.get("statement", "")).strip():
            findings.append({"status": "incomplete_claim", "claim_id": ident or None, "heuristic": False})
        if claim.get("status") not in {"verified", "unverified", "disputed", "historical"}:
            findings.append({"status": "invalid_claim_status", "claim_id": ident, "value": claim.get("status"), "heuristic": False})
        if claim.get("classification") not in {"implemented", "tested", "documented", "intent", "observed", "hypothesis", "historical"}:
            findings.append({"status": "invalid_claim_classification", "claim_id": ident, "value": claim.get("classification"), "heuristic": False})
        if not isinstance(refs, list):
            findings.append({"status": "malformed_references", "claim_id": ident, "heuristic": False})
            refs = []
        if ident in ids:
            findings.append({"status": "duplicate_claim_id", "claim_id": ident, "heuristic": False})
        ids.add(ident)
        if claim.get("status") == "verified" and not refs:
            findings.append({"status": "verified_without_evidence", "claim_id": ident, "heuristic": False})
        elif claim.get("status") == "unverified":
            findings.append({"status": "unverified_claim", "claim_id": ident, "classification": claim.get("classification"), "heuristic": False})
        elif claim.get("status") == "disputed":
            findings.append({"status": "disputed_claim", "claim_id": ident, "classification": claim.get("classification"), "heuristic": False})
        for ref in refs:
            if not isinstance(ref, dict):
                findings.append({"status": "malformed_reference", "claim_id": ident, "heuristic": False})
                continue
            path = str(ref.get("path", ""))
            allowed_ref_kinds = {"implementation", "test", "contract", "schema", "configuration", "decision", "git", "execution", "documentation", "other"}
            if not path or ref.get("kind") not in allowed_ref_kinds:
                findings.append({"status": "incomplete_reference", "claim_id": ident, "path": path or None, "kind": ref.get("kind"), "heuristic": False})
            candidate = root / path
            try:
                candidate.resolve().relative_to(root.resolve())
                contained = True
            except ValueError:
                contained = False
            if path and not contained:
                findings.append({"status": "reference_outside_root", "claim_id": ident, "path": path, "heuristic": False})
            elif path and not candidate.exists():
                findings.append({"status": "missing_reference_path", "claim_id": ident, "path": path, "heuristic": False})
            line_start = ref.get("line_start")
            line_end = ref.get("line_end")
            valid_line_values = all(value is None or (isinstance(value, int) and not isinstance(value, bool) and value >= 1) for value in (line_start, line_end))
            if not valid_line_values:
                findings.append({"status": "invalid_reference_line", "claim_id": ident, "path": path, "line_start": line_start, "line_end": line_end, "heuristic": False})
            elif line_start is not None and line_end is not None and line_start > line_end:
                findings.append({"status": "invalid_reference_line_range", "claim_id": ident, "path": path, "line_start": line_start, "line_end": line_end, "heuristic": False})
            elif path and contained and candidate.is_file() and (line_start is not None or line_end is not None):
                line_count = len(read_text(candidate).splitlines())
                requested_line = line_end if line_end is not None else line_start
                if requested_line > line_count:
                    findings.append({"status": "reference_line_out_of_range", "claim_id": ident, "path": path, "requested_line": requested_line, "line_count": line_count, "heuristic": False})
            revision = str(ref.get("revision", ""))
            if revision and not git_revision_exists(root, revision):
                findings.append({"status": "missing_reference_revision", "claim_id": ident, "path": path, "revision": revision, "heuristic": False})
            effective_revision = revision or map_revision
            if path and contained and effective_revision not in {"", "HEAD", "WORKTREE"} and git_revision_exists(root, effective_revision):
                if not git_path_exists(root, effective_revision, path):
                    findings.append({"status": "missing_reference_at_revision", "claim_id": ident, "path": path, "revision": effective_revision, "heuristic": False})
            if revision and map_revision and revision != map_revision and revision not in {"HEAD", "WORKTREE"}:
                findings.append({"status": "revision_differs_from_map", "claim_id": ident, "path": path, "map_revision": map_revision, "reference_revision": revision, "heuristic": False, "note": "May be intentional for historical evidence; review explicitly."})
    return {"tool": "evidence", "schema_version": VERSION, "root": str(root.resolve()), "evidence_map": str(evidence_path), "findings": findings, "summary": {"claims": len(data["claims"]), "references": sum(len(c.get("refs", [])) for c in data["claims"] if isinstance(c, dict)), "structural_findings": len(findings), "semantic_claims_verified": False}}


def quality_report(report_paths: list[Path]) -> dict[str, Any]:
    sources = []
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path in report_paths:
        report = load_json(path)
        name = str(report.get("tool", path.stem)) if isinstance(report, dict) else path.stem
        findings = report.get("findings", []) if isinstance(report, dict) else []
        for finding in findings:
            status = str(finding.get("status", "unspecified"))
            grouped[status].append({"source_report": str(path), "tool": name, **finding})
        sources.append({"report": str(path), "tool": name, "findings": len(findings)})
    all_findings = [f for key in sorted(grouped) for f in grouped[key]]
    return {"tool": "report", "schema_version": VERSION, "sources": sources, "categories": {key: grouped[key] for key in sorted(grouped)}, "findings": all_findings, "summary": {"reports": len(sources), "findings": len(all_findings), "note": "No composite documentation-quality score is calculated."}}


def add_output_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--output", type=Path, help="write JSON to this path; default is stdout")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local documentation inventory, analysis, and validation tools.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inventory", help="inventory documents, links, code refs, generated/orphan/duplicate candidates")
    p.add_argument("root", type=Path); add_output_arg(p)
    p = sub.add_parser("links", help="check local links, anchors, images, and renderer-specific candidates")
    p.add_argument("root", type=Path); p.add_argument("--renderer", choices=["commonmark", "gfm", "both"], default="both"); p.add_argument("--base"); p.add_argument("--head"); add_output_arg(p)
    p = sub.add_parser("coverage", help="compare explicit JSON surfaces/OpenAPI operations with docs")
    p.add_argument("root", type=Path); p.add_argument("--manifest", type=Path); p.add_argument("--openapi", type=Path, action="append", default=[]); add_output_arg(p)
    p = sub.add_parser("drift", help="find heuristic route/config/model/command drift candidates")
    p.add_argument("root", type=Path); add_output_arg(p)
    p = sub.add_parser("impact", help="map changed sources to confirmed and possible docs")
    p.add_argument("root", type=Path); p.add_argument("--changed-files", nargs="*", default=[]); p.add_argument("--base"); p.add_argument("--head"); p.add_argument("--map", dest="mapping", type=Path); add_output_arg(p)
    p = sub.add_parser("examples", help="parse supported fenced examples; optional allowlisted safe shell")
    p.add_argument("root", type=Path); p.add_argument("--timeout", type=float, default=2.0); p.add_argument("--execute-safe", action="store_true"); add_output_arg(p)
    p = sub.add_parser("terms", help="audit aliases, deprecated names, acronyms, and glossary collisions")
    p.add_argument("root", type=Path); p.add_argument("--glossary", required=True, type=Path); add_output_arg(p)
    p = sub.add_parser("graph", help="build a local documentation/code-reference graph")
    p.add_argument("root", type=Path); p.add_argument("--map", dest="mapping", type=Path); p.add_argument("--manifest", type=Path); add_output_arg(p)
    p = sub.add_parser("evidence", help="validate evidence-map paths and revision references")
    p.add_argument("root", type=Path); p.add_argument("evidence_map", type=Path); add_output_arg(p)
    p = sub.add_parser("report", help="combine tool JSON reports without a composite score")
    p.add_argument("reports", nargs="+", type=Path); add_output_arg(p)
    return parser


def emit(result: dict[str, Any], output: Path | None) -> None:
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "inventory": result = inventory(args.root.resolve())
        elif args.command == "links": result = link_check(args.root.resolve(), args.renderer, args.base, args.head)
        elif args.command == "coverage": result = coverage(args.root.resolve(), args.manifest.resolve() if args.manifest else None, [p.resolve() for p in args.openapi])
        elif args.command == "drift": result = drift(args.root.resolve())
        elif args.command == "impact": result = impact(args.root.resolve(), args.changed_files, args.mapping.resolve() if args.mapping else None, args.base, args.head)
        elif args.command == "examples":
            if args.timeout <= 0: raise ToolError("--timeout must be greater than zero")
            result = validate_examples(args.root.resolve(), args.timeout, args.execute_safe)
        elif args.command == "terms": result = audit_terms(args.root.resolve(), args.glossary.resolve())
        elif args.command == "graph": result = graph(args.root.resolve(), args.mapping.resolve() if args.mapping else None, args.manifest.resolve() if args.manifest else None)
        elif args.command == "evidence": result = validate_evidence(args.root.resolve(), args.evidence_map.resolve())
        elif args.command == "report": result = quality_report([p.resolve() for p in args.reports])
        else: raise ToolError(f"unknown command: {args.command}")
        emit(result, args.output)
        return 0
    except ToolError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
