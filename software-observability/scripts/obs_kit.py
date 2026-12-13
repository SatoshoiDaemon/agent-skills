#!/usr/bin/env python3
"""Small, dependency-free observability analysis helpers.

All estimators are local and deterministic. They do not contact backends or
upload input data. Heuristic findings are leads for review, not proof.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Iterable


TIME_KEYS = ("timestamp", "time", "ts", "@timestamp", "start_time", "startTime")
MAX_INPUT_BYTES = 64 * 1024 * 1024
LEVEL_KEYS = ("severity", "level", "log.level")
CORRELATION_KEYS = ("request_id", "correlation_id", "trace_id", "job_id", "operation_id")
SENSITIVE_KEY = re.compile(r"pass(word)?|secret|token|authorization|cookie|email|phone|card|ssn|private.?key", re.I)
SENSITIVE_VALUE = re.compile(
    r"(?i)(bearer\s+[A-Za-z0-9._~+/=-]{12,}|(?:api[_-]?key|password|secret|token)\s*[:=]\s*\S+|\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b)"
)
UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", re.I)
NUMBER_RE = re.compile(r"\b\d{3,}\b")


class InputError(ValueError):
    """Raised for malformed or unsupported user input."""


def read_text(path: str) -> str:
    if path == "-":
        stream = getattr(sys.stdin, "buffer", None)
        raw = stream.read(MAX_INPUT_BYTES + 1) if stream is not None else sys.stdin.read(MAX_INPUT_BYTES + 1).encode("utf-8")
        if len(raw) > MAX_INPUT_BYTES:
            raise InputError(f"stdin exceeds the {MAX_INPUT_BYTES}-byte input limit; analyze a smaller sample")
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise InputError("stdin must be UTF-8") from exc
    try:
        with Path(path).open("rb") as source:
            raw = source.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise InputError(f"{path} exceeds the {MAX_INPUT_BYTES}-byte input limit; analyze a smaller sample")
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InputError(f"{path} must be UTF-8") from exc
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc


def read_json(path: str) -> Any:
    raw = read_text(path)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InputError(f"{path}: expected JSON ({exc})") from exc


def read_records(path: str) -> list[dict[str, Any]]:
    raw = read_text(path)
    if not raw.strip():
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = None
    if parsed is not None:
        if isinstance(parsed, list):
            return [item if isinstance(item, dict) else {"message": str(item)} for item in parsed]
        if isinstance(parsed, dict):
            for key in ("records", "logs", "events", "spans", "series"):
                value = parsed.get(key)
                if isinstance(value, list):
                    return [item if isinstance(item, dict) else {"message": str(item)} for item in value]
            return [parsed]
        return [{"message": str(parsed)}]

    records = []
    for line_number, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            records.append({"message": line, "_line": line_number, "_format": "text"})
            continue
        records.append(value if isinstance(value, dict) else {"message": str(value), "_line": line_number})
    return records


def first(record: dict[str, Any], keys: Iterable[str], default: Any = None) -> Any:
    for key in keys:
        if key in record and record[key] is not None:
            return record[key]
    return default


def parse_time(value: Any) -> float | None:
    """Return Unix seconds, accepting ISO-8601 strings and numeric seconds/ns."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (float, int)):
        number = float(value)
        if number > 1e17:  # common Unix nanosecond representation
            return number / 1e9
        if number > 1e14:  # common Unix microsecond representation
            return number / 1e6
        if number > 1e11:  # common Unix millisecond representation
            return number / 1e3
        return number
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    try:
        numeric = float(text)
        return parse_time(numeric)
    except ValueError:
        pass
    try:
        parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.timestamp()
    except ValueError:
        return None


def timestamp(record: dict[str, Any]) -> float | None:
    return parse_time(first(record, TIME_KEYS))


def _message(record: dict[str, Any]) -> str:
    value = first(record, ("event", "message", "msg", "name"), "")
    return str(value)


def _signature(record: dict[str, Any]) -> str:
    explicit = first(record, ("error_type", "exception.type", "code", "event"))
    if explicit:
        return str(explicit)
    message = _message(record).strip()
    message = UUID_RE.sub("<uuid>", message)
    message = NUMBER_RE.sub("<n>", message)
    return message[:180] or "<empty>"


def analyze_logs(records: list[dict[str, Any]], top: int = 20) -> dict[str, Any]:
    levels: collections.Counter[str] = collections.Counter()
    signatures: collections.Counter[str] = collections.Counter()
    ids: dict[str, list[int]] = collections.defaultdict(list)
    times: list[tuple[float, int]] = []
    for index, record in enumerate(records):
        level = str(first(record, LEVEL_KEYS, "unknown")).lower()
        levels[level] += 1
        signatures[_signature(record)] += 1
        for key in CORRELATION_KEYS:
            if record.get(key) is not None:
                ids[f"{key}:{record[key]}"] .append(index)
        ts = timestamp(record)
        if ts is not None:
            times.append((ts, index))

    temporal: dict[str, Any] = {"timestamped_records": len(times), "untimestamped_records": len(records) - len(times)}
    if times:
        ordered = sorted(times)
        temporal["first"] = dt.datetime.fromtimestamp(ordered[0][0], dt.timezone.utc).isoformat()
        temporal["last"] = dt.datetime.fromtimestamp(ordered[-1][0], dt.timezone.utc).isoformat()
        midpoint = ordered[0][0] + (ordered[-1][0] - ordered[0][0]) / 2
        early: collections.Counter[str] = collections.Counter()
        late: collections.Counter[str] = collections.Counter()
        for ts, index in ordered:
            (early if ts <= midpoint else late)[_signature(records[index])] += 1
        temporal["period_comparison"] = {
            "split_at": dt.datetime.fromtimestamp(midpoint, dt.timezone.utc).isoformat(),
            "earlier_top": [{"signature": k, "count": v} for k, v in early.most_common(top)],
            "later_top": [{"signature": k, "count": v} for k, v in late.most_common(top)],
            "note": "Descriptive split at the timestamp midpoint; not a seasonality-adjusted comparison.",
        }
    return {
        "records": len(records),
        "levels": dict(sorted(levels.items())),
        "top_signatures": [{"signature": k, "count": v} for k, v in signatures.most_common(top)],
        "correlations": [
            {"identifier": key, "record_indexes": indexes}
            for key, indexes in sorted(ids.items())
        ],
        "time": temporal,
        "limitations": ["Text signatures are heuristic.", "Record indexes are zero-based positions in input order."],
    }


def audit_logs(records: list[dict[str, Any]]) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    key_counts: collections.Counter[str] = collections.Counter()
    schema_counts: collections.Counter[tuple[str, ...]] = collections.Counter()
    duplicate_counts: collections.Counter[tuple[str, str]] = collections.Counter()
    severity_counts: collections.Counter[str] = collections.Counter()
    for index, record in enumerate(records):
        keys = tuple(sorted(k for k in record if not k.startswith("_")))
        schema_counts[keys] += 1
        key_counts.update(keys)
        level = first(record, LEVEL_KEYS)
        if level is None:
            findings.append({"record": index, "kind": "missing_severity", "confidence": "high"})
        else:
            normalized = str(level).strip().lower()
            severity_counts[normalized] += 1
            if normalized not in {"trace", "debug", "info", "notice", "warn", "warning", "error", "err", "critical", "fatal", "alert", "emergency"}:
                findings.append({"record": index, "kind": "unrecognized_severity", "field": str(level), "confidence": "heuristic"})
        if timestamp(record) is None:
            findings.append({"record": index, "kind": "missing_or_unparseable_timestamp", "confidence": "high"})
        message = _message(record)
        if not message.strip():
            findings.append({"record": index, "kind": "missing_message_or_event_name", "confidence": "high"})
        elif message.strip().lower() in {"error", "failed", "exception", "something went wrong"}:
            findings.append({"record": index, "kind": "ambiguous_message", "confidence": "heuristic"})
        if first(record, ("operation", "route", "endpoint")) and not any(record.get(key) is not None for key in CORRELATION_KEYS):
            findings.append({"record": index, "kind": "correlation_context_may_be_missing", "confidence": "heuristic"})
        for key, value in record.items():
            if SENSITIVE_KEY.search(key):
                findings.append({"record": index, "kind": "potentially_sensitive_field", "field": key, "confidence": "heuristic"})
            if isinstance(value, str) and SENSITIVE_VALUE.search(value):
                findings.append({"record": index, "kind": "potential_sensitive_value", "field": key, "confidence": "heuristic"})
        duplicate_counts[(str(first(record, LEVEL_KEYS, "unknown")), _signature(record))] += 1

    repeated = [
        {"level": level, "signature": sig, "count": count}
        for (level, sig), count in duplicate_counts.items()
        if count > 1
    ]
    common_fields = [key for key, count in key_counts.items() if count / max(1, len(records)) >= 0.8]
    return {
        "records": len(records),
        "common_fields_80_percent": sorted(common_fields),
        "severity_variants": dict(sorted(severity_counts.items())),
        "severity_aliases_to_review": [name for name in ("warn", "warning", "err", "error", "critical", "fatal") if severity_counts[name]],
        "schema_variants": [{"fields": list(keys), "count": count} for keys, count in schema_counts.most_common()],
        "repeated_signatures": sorted(repeated, key=lambda item: (-item["count"], item["signature"])),
        "findings": findings,
        "heuristic_notice": "Findings are pattern-based leads. Review context; no result proves that logs are safe, useful, or complete.",
    }


def _nonnegative_number(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise InputError(f"{field} must be numeric") from exc
    if not math.isfinite(number) or number < 0:
        raise InputError(f"{field} must be finite and non-negative")
    return number


def _finite_number(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise InputError(f"{field} must be numeric") from exc
    if not math.isfinite(number):
        raise InputError(f"{field} must be finite")
    return number


def estimate_cost(model: dict[str, Any]) -> dict[str, Any]:
    retention = _nonnegative_number(model.get("retention_days", 30), "retention_days")
    compression = _nonnegative_number(model.get("compression_ratio", 1), "compression_ratio")
    if compression > 1:
        raise InputError("compression_ratio must be between 0 and 1")
    replicas = _nonnegative_number(model.get("replication_factor", 1), "replication_factor")
    if replicas < 1:
        raise InputError("replication_factor must be at least 1")
    daily_bytes: dict[str, float] = {}
    assumptions: list[str] = []

    logs = model.get("logs", {})
    if logs:
        rate = _nonnegative_number(logs.get("events_per_second", 0), "logs.events_per_second")
        size = _nonnegative_number(logs.get("avg_bytes_per_event", 0), "logs.avg_bytes_per_event")
        sample = _nonnegative_number(logs.get("sampling_rate", 1), "logs.sampling_rate")
        if sample > 1:
            raise InputError("logs.sampling_rate must be between 0 and 1")
        daily_bytes["logs"] = rate * size * 86400 * sample
        assumptions.append("Log sampling is treated as a uniform retained fraction.")
    traces = model.get("traces", {})
    if traces:
        rate = _nonnegative_number(traces.get("operations_per_second", 0), "traces.operations_per_second")
        spans = _nonnegative_number(traces.get("spans_per_operation", 0), "traces.spans_per_operation")
        size = _nonnegative_number(traces.get("avg_bytes_per_span", 0), "traces.avg_bytes_per_span")
        sample = _nonnegative_number(traces.get("sampling_rate", 1), "traces.sampling_rate")
        if sample > 1:
            raise InputError("traces.sampling_rate must be between 0 and 1")
        daily_bytes["traces"] = rate * spans * size * 86400 * sample
        assumptions.append("Trace volume is estimated from average spans and a uniform sampling fraction; error-aware sampling can differ.")
    metrics = model.get("metrics", {})
    if metrics:
        series = _nonnegative_number(metrics.get("active_series", 0), "metrics.active_series")
        samples = _nonnegative_number(metrics.get("samples_per_series_per_second", 0), "metrics.samples_per_series_per_second")
        size = _nonnegative_number(metrics.get("avg_bytes_per_sample", 0), "metrics.avg_bytes_per_sample")
        daily_bytes["metrics"] = series * samples * size * 86400
        assumptions.append("Metric samples use a flat active-series rate; backend indexing, batching and chunk overhead are excluded.")

    raw_daily = sum(daily_bytes.values())
    stored_daily = raw_daily * compression * replicas
    retained_gb = stored_daily * retention / 1_000_000_000
    daily_gb = raw_daily / 1_000_000_000
    monthly_gb = daily_gb * 30.4375
    prices = model.get("prices", {})
    cost_parts: dict[str, float] = {}
    if "ingest_per_gb" in prices:
        cost_parts["monthly_ingest"] = monthly_gb * _nonnegative_number(prices["ingest_per_gb"], "prices.ingest_per_gb")
    if "storage_per_gb_month" in prices:
        cost_parts["monthly_storage"] = retained_gb * _nonnegative_number(prices["storage_per_gb_month"], "prices.storage_per_gb_month")
    if "transfer_per_gb" in prices:
        cost_parts["monthly_transfer"] = monthly_gb * _nonnegative_number(prices["transfer_per_gb"], "prices.transfer_per_gb")
    assumptions.extend([
        "GB uses decimal 1,000,000,000 bytes; month uses 30.4375 days.",
        "Compression ratio is stored bytes divided by raw bytes; replicas multiply stored volume.",
        "Infrastructure CPU, memory, query/index overhead, minimum fees, tax and workload burst are not inferred.",
    ])
    return {
        "raw_gb_per_day_by_signal": {key: value / 1_000_000_000 for key, value in daily_bytes.items()},
        "raw_gb_per_day": daily_gb,
        "raw_gb_per_30_4375_days": monthly_gb,
        "estimated_retained_storage_gb": retained_gb,
        "retention_days": retention,
        "compression_ratio": compression,
        "replication_factor": replicas,
        "estimated_monthly_cost": cost_parts,
        "estimated_monthly_cost_total": sum(cost_parts.values()) if cost_parts else None,
        "assumptions": assumptions,
    }


def analyze_cardinality(data: Any, dimensions: list[str] | None = None) -> dict[str, Any]:
    if isinstance(data, list):
        records, specs = data, []
    elif isinstance(data, dict):
        records = data.get("records", data.get("series", data.get("samples", [])))
        specs = data.get("dimensions", [])
        if not isinstance(records, list):
            records = []
    else:
        raise InputError("cardinality input must be an object, array, or JSON Lines records")
    if dimensions is None and specs:
        dimensions = [str(spec.get("name")) for spec in specs if isinstance(spec, dict) and spec.get("name")]
    if dimensions is None:
        dimensions = sorted({str(key) for row in records if isinstance(row, dict) for key in row if key not in {"metric", "name", "timestamp", "value"}})
    observed_counts: dict[str, int] = {}
    unbounded: list[str] = []
    potential_counts: dict[str, int | None] = {}
    spec_by_name = {str(item.get("name")): item for item in specs if isinstance(item, dict) and item.get("name")}
    for name in dimensions:
        spec = spec_by_name.get(name, {})
        values = {json.dumps(row[name], sort_keys=True, default=str) for row in records if isinstance(row, dict) and name in row and row[name] is not None}
        if not values and isinstance(spec.get("values"), list):
            values = {json.dumps(value, sort_keys=True, default=str) for value in spec["values"]}
        declared = spec.get("distinct_observed")
        count = len(values) if values else int(declared or 0)
        observed_counts[name] = count
        max_values = spec.get("potential_values", spec.get("max_values"))
        if spec.get("unbounded") or re.search(r"(^|_)(id|uuid|email|url|user|request|session)(_|$)", name, re.I):
            unbounded.append(name)
        potential_counts[name] = int(max_values) if max_values is not None else (count if count else None)
    observed_combinations = {
        tuple(json.dumps(row.get(name), sort_keys=True, default=str) for name in dimensions)
        for row in records if isinstance(row, dict) and all(name in row and row[name] is not None for name in dimensions)
    }
    theoretical = 1
    known_bound = True
    for count in potential_counts.values():
        if count is None:
            known_bound = False
            break
        theoretical *= count
    return {
        "dimensions": [
            {"name": name, "distinct_observed": observed_counts[name], "potential_values": potential_counts[name], "unbounded_suspected": name in unbounded}
            for name in dimensions
        ],
        "observed_combinations": len(observed_combinations) if records else None,
        "theoretical_combinations": theoretical if known_bound else None,
        "unbounded_suspected_dimensions": unbounded,
        "notes": [
            "Observed counts are limited to supplied records and may miss growth.",
            "Theoretical combinations multiply declared per-dimension bounds; impossible combinations can make this an overestimate.",
            "Names suggesting IDs/URLs are heuristic flags; review semantic cardinality and privacy before acting.",
        ],
    }


def calculate_slo(data: dict[str, Any]) -> dict[str, Any]:
    targets = data.get("targets", [])
    if not isinstance(targets, list):
        raise InputError("targets must be an array of fractions")
    default_target = targets[0] if targets else 0
    target = _nonnegative_number(data.get("target", data.get("slo_target", default_target)), "target")
    if target > 1:
        raise InputError("target must be a fraction between 0 and 1")
    total = _nonnegative_number(data.get("total_events", data.get("eligible_events", 0)), "total_events")
    bad = _nonnegative_number(data.get("bad_events", data.get("invalid_events", 0)), "bad_events")
    if bad > total:
        raise InputError("bad_events cannot exceed total_events")
    budget_fraction = 1 - target
    allowed = total * budget_fraction
    if math.isclose(allowed, round(allowed), rel_tol=0, abs_tol=1e-10):
        allowed = float(round(allowed))
    remaining = allowed - bad
    if abs(remaining) < 1e-10:
        remaining = 0.0
    achieved = (total - bad) / total if total else None
    bad_ratio = bad / total if total else None
    burn = bad_ratio / budget_fraction if total and budget_fraction else (0.0 if total and bad == 0 else None)
    comparison = []
    for index, raw_target in enumerate(targets):
        candidate = _nonnegative_number(raw_target, f"targets[{index}]")
        if candidate > 1:
            raise InputError(f"targets[{index}] must be a fraction between 0 and 1")
        candidate_budget = 1 - candidate
        candidate_allowed = total * candidate_budget
        candidate_remaining = candidate_allowed - bad
        if math.isclose(candidate_allowed, round(candidate_allowed), rel_tol=0, abs_tol=1e-10):
            candidate_allowed = float(round(candidate_allowed))
            candidate_remaining = candidate_allowed - bad
        if abs(candidate_remaining) < 1e-10:
            candidate_remaining = 0.0
        comparison.append({
            "target": candidate,
            "allowed_bad_events": candidate_allowed,
            "budget_remaining_events": max(0.0, candidate_remaining),
            "budget_overrun_events": max(0.0, -candidate_remaining),
            "burn_rate": bad_ratio / candidate_budget if bad_ratio is not None and candidate_budget else (0.0 if bad_ratio == 0 else None),
        })
    duration = data.get("observed_duration_seconds")
    period = data.get("target_period_seconds")
    seconds_left = None
    if duration is not None and period is not None and burn is not None and burn > 0:
        elapsed = _nonnegative_number(duration, "observed_duration_seconds")
        target_period = _nonnegative_number(period, "target_period_seconds")
        if target_period > elapsed and remaining > 0 and bad > 0:
            # Constant burn rate extrapolation only; remaining event budget scales by the observed rate.
            bad_per_second = bad / elapsed if elapsed > 0 else 0
            seconds_left = remaining / bad_per_second if bad_per_second else None
    return {
        "target": target,
        "eligible_events": int(total) if total.is_integer() else total,
        "bad_events": int(bad) if bad.is_integer() else bad,
        "observed_success_ratio": achieved,
        "observed_bad_ratio": bad_ratio,
        "allowed_bad_events_at_current_denominator": allowed,
        "budget_consumed_events": bad,
        "budget_remaining_events": max(0.0, remaining),
        "budget_overrun_events": max(0.0, -remaining),
        "burn_rate": burn,
        "target_comparison": comparison,
        "estimated_seconds_until_budget_exhaustion": seconds_left,
        "assumptions": [
            "Events share one eligibility definition and observation window.",
            "Burn rate is observed bad-event ratio divided by the allowed bad-event ratio.",
            "Exhaustion extrapolation assumes a constant observed bad-event rate; it is omitted when inputs are insufficient.",
        ],
    }


def _otel_spans(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if not isinstance(data, dict):
        raise InputError("trace input must be a JSON object or array")
    if isinstance(data.get("spans"), list):
        return [item for item in data["spans"] if isinstance(item, dict)]
    result = []
    for resource in data.get("resourceSpans", []):
        resource_attrs = {}
        if isinstance(resource, dict):
            for attr in (resource.get("resource") or {}).get("attributes", []):
                if isinstance(attr, dict):
                    resource_attrs[attr.get("key")] = attr.get("value", {}).get("stringValue", attr.get("value"))
            for scope in resource.get("scopeSpans", resource.get("instrumentationLibrarySpans", [])):
                if not isinstance(scope, dict):
                    continue
                for span in scope.get("spans", []):
                    if not isinstance(span, dict):
                        continue
                    normalized = dict(span)
                    normalized["trace_id"] = span.get("traceId")
                    normalized["span_id"] = span.get("spanId")
                    normalized["parent_span_id"] = span.get("parentSpanId") or None
                    normalized["start_time"] = span.get("startTimeUnixNano")
                    normalized["end_time"] = span.get("endTimeUnixNano")
                    normalized["service"] = resource_attrs.get("service.name")
                    status = span.get("status", {})
                    normalized["status"] = "error" if status.get("code") in (2, "STATUS_CODE_ERROR", "ERROR") else status.get("code", "unset")
                    result.append(normalized)
    if result:
        return result
    raise InputError("no spans found; expected spans[] or OTLP resourceSpans[].scopeSpans[].spans[]")


def analyze_traces(data: Any) -> dict[str, Any]:
    raw_spans = _otel_spans(data)
    spans: dict[str, dict[str, Any]] = {}
    duplicates: list[str] = []
    for index, raw in enumerate(raw_spans):
        span_id = str(first(raw, ("span_id", "spanId", "id"), f"<missing-{index}>"))
        if span_id in spans:
            duplicates.append(span_id)
            span_id = f"{span_id}#duplicate-{index}"
        start = parse_time(first(raw, ("start_time", "startTimeUnixNano", "start", "timestamp")))
        end = parse_time(first(raw, ("end_time", "endTimeUnixNano", "end")))
        status = str(first(raw, ("status", "status_code", "statusCode"), "unset")).lower()
        spans[span_id] = {
            "span_id": span_id,
            "trace_id": str(first(raw, ("trace_id", "traceId"), "<missing>")),
            "parent_span_id": first(raw, ("parent_span_id", "parentSpanId")),
            "name": str(first(raw, ("name", "operation"), "<unnamed>")),
            "service": first(raw, ("service", "service_name")),
            "start": start,
            "end": end,
            "duration_seconds": max(0.0, end - start) if start is not None and end is not None else None,
            "error": status in {"error", "2", "status_code_error"},
            "links": first(raw, ("links",), []),
            "attributes": first(raw, ("attributes",), {}),
        }
    children: dict[str, list[str]] = collections.defaultdict(list)
    missing_parents: list[str] = []
    temporal_anomalies: list[str] = []
    for span_id, span in spans.items():
        parent = span["parent_span_id"]
        if parent:
            parent = str(parent)
            if parent not in spans:
                missing_parents.append(span_id)
            else:
                children[parent].append(span_id)
                child, parent_span = spans[span_id], spans[parent]
                if child["start"] is not None and parent_span["start"] is not None and child["start"] < parent_span["start"]:
                    temporal_anomalies.append(span_id)
                if child["end"] is not None and parent_span["end"] is not None and child["end"] > parent_span["end"]:
                    temporal_anomalies.append(span_id)

    visited: set[str] = set()
    cyclic: list[str] = []

    def longest_path(node: str, stack: set[str]) -> float:
        if node in stack:
            cyclic.append(node)
            return 0.0
        stack.add(node)
        duration = spans[node]["duration_seconds"] or 0.0
        tail = max((longest_path(child, stack) for child in children.get(node, [])), default=0.0)
        stack.remove(node)
        visited.add(node)
        return duration + tail

    roots = [sid for sid, span in spans.items() if not span["parent_span_id"] or str(span["parent_span_id"]) not in spans]
    path_estimates = {root: longest_path(root, set()) for root in roots}
    for span_id in spans:
        if span_id not in visited:
            path_estimates[span_id] = longest_path(span_id, set())
    starts = [span["start"] for span in spans.values() if span["start"] is not None]
    ends = [span["end"] for span in spans.values() if span["end"] is not None]
    durations = [span["duration_seconds"] for span in spans.values() if span["duration_seconds"] is not None]
    by_trace: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for span in spans.values():
        by_trace[span["trace_id"]].append(span)
    trace_summaries = []
    retry_candidates = []
    linked_spans = []
    for trace_id, group in sorted(by_trace.items()):
        group_starts = [span["start"] for span in group if span["start"] is not None]
        group_ends = [span["end"] for span in group if span["end"] is not None]
        fanout = max((len(children.get(span["span_id"], [])) for span in group), default=0)
        name_counts = collections.Counter(span["name"] for span in group)
        for name, count in name_counts.items():
            if count > 1:
                retry_candidates.append({"trace_id": trace_id, "operation": name, "span_count": count, "interpretation": "Repeated operation name; may indicate retries or legitimate repetition."})
        for span in group:
            if span["links"]:
                linked_spans.append({"span_id": span["span_id"], "link_count": len(span["links"]) if isinstance(span["links"], list) else None})
        trace_summaries.append({
            "trace_id": trace_id,
            "spans": len(group),
            "errors": sum(1 for span in group if span["error"]),
            "wall_duration_seconds": max(0.0, max(group_ends) - min(group_starts)) if group_starts and group_ends else None,
            "max_direct_fanout": fanout,
        })
    return {
        "span_count": len(spans),
        "trace_count": len(by_trace),
        "error_spans": sum(1 for span in spans.values() if span["error"]),
        "span_duration_seconds": {"min": min(durations) if durations else None, "max": max(durations) if durations else None},
        "trace_summaries": trace_summaries,
        "retry_candidates": retry_candidates,
        "spans_with_links": linked_spans,
        "longest_parent_child_chain_estimate_seconds": max(path_estimates.values(), default=0.0),
        "root_ids_used_for_chain_estimate": list(path_estimates),
        "missing_parent_span_ids": missing_parents,
        "child_parent_temporal_anomaly_span_ids": sorted(set(temporal_anomalies)),
        "duplicate_span_ids": duplicates,
        "cycles_detected": sorted(set(cyclic)),
        "untimed_span_ids": [sid for sid, span in spans.items() if span["duration_seconds"] is None],
        "timeline": [
            {"span_id": span["span_id"], "name": span["name"], "service": span["service"], "start_unix_seconds": span["start"], "duration_seconds": span["duration_seconds"], "error": span["error"]}
            for span in sorted(spans.values(), key=lambda item: (item["start"] is None, item["start"] or 0, item["span_id"]))
        ],
        "limitations": [
            "Longest parent-child duration sum is an estimate, not a proven critical path; children can overlap.",
            "Clock skew, partial traces, sampling, and absent spans are not repaired.",
            "Only common OTLP JSON resourceSpans/scopeSpans/spans nesting is normalized; this is not a full OTLP validator.",
        ],
    }


def evaluate_alerts(data: dict[str, Any]) -> dict[str, Any]:
    configured_policies = data.get("policies")
    if isinstance(configured_policies, list):
        results = []
        for index, entry in enumerate(configured_policies):
            if not isinstance(entry, dict):
                continue
            policy = entry.get("policy", entry)
            result = evaluate_alerts({"series": data.get("series", data.get("points", [])), "policy": policy})
            results.append({"name": entry.get("name", f"policy_{index + 1}"), "result": result})
        summaries = [{"name": item["name"], "final_state": item["result"]["final_state"], "notifications": item["result"]["alert_notifications"], "transitions": item["result"]["state_transitions"]} for item in results]
        return {
            "policy_count": len(results),
            "policies": results,
            "configuration_comparison": summaries,
            "limitations": ["Replays the same series against each policy; does not simulate routing, suppression, grouping, or time-series backend semantics."],
        }
    points = data.get("series", data.get("points", []))
    policy = data.get("policy", data)
    if not isinstance(points, list):
        raise InputError("alerts input requires series[] points")
    mode = policy.get("mode", "threshold")
    operator = policy.get("operator", "gt")
    valid_ops = {"gt", "gte", "lt", "lte"}
    if operator not in valid_ops:
        raise InputError("policy.operator must be gt, gte, lt, or lte")
    window = int(policy.get("window_points", 1))
    min_points = int(policy.get("min_points", window))
    if window < 1 or min_points < 1 or min_points > window:
        raise InputError("window_points and min_points must be positive, with min_points <= window_points")
    threshold = _finite_number(policy.get("threshold", 0), "policy.threshold")
    if mode == "burn_rate":
        target = _nonnegative_number(policy.get("slo_target", 0), "policy.slo_target")
        if not 0 <= target < 1:
            raise InputError("burn_rate mode requires 0 <= slo_target < 1")
        threshold = _nonnegative_number(policy.get("burn_rate_factor", threshold), "policy.burn_rate_factor")
        for point in points:
            if isinstance(point, dict) and point.get("value") is not None:
                bad_ratio = _nonnegative_number(point["value"], "series.value")
                point["value"] = bad_ratio / (1 - target)
    elif mode not in {"threshold", "rate"}:
        raise InputError("policy.mode must be threshold, rate, or burn_rate")
    resolve_threshold = policy.get("resolve_threshold")
    if resolve_threshold is not None:
        resolve_threshold = _finite_number(resolve_threshold, "policy.resolve_threshold")
    missing_policy = policy.get("missing_policy", "preserve")
    if missing_policy not in {"preserve", "alert", "resolve"}:
        raise InputError("missing_policy must be preserve, alert, or resolve")

    def compare(value: float, limit: float, op: str) -> bool:
        return {"gt": value > limit, "gte": value >= limit, "lt": value < limit, "lte": value <= limit}[op]

    ordered = sorted(enumerate(points), key=lambda item: (timestamp(item[1]) is None, timestamp(item[1]) or 0, item[0]))
    state = "ok"
    notifications = 0
    transitions = 0
    output = []
    recent: collections.deque[float] = collections.deque(maxlen=window)
    previous_counter: float | None = None
    previous_timestamp: float | None = None
    for original_index, point in ordered:
        value = point.get("value") if isinstance(point, dict) else None
        if mode == "rate":
            current_timestamp = timestamp(point) if isinstance(point, dict) else None
            if value is None or current_timestamp is None:
                value = None
            else:
                current_counter = _nonnegative_number(value, f"series[{original_index}].value")
                interval = current_timestamp - previous_timestamp if previous_timestamp is not None else 0
                if previous_counter is None or interval <= 0 or current_counter < previous_counter:
                    value = None
                else:
                    value = (current_counter - previous_counter) / interval
                previous_counter = current_counter
                previous_timestamp = current_timestamp
        if value is None:
            if missing_policy == "alert":
                next_state = "alert"
            elif missing_policy == "resolve":
                next_state = "ok"
            else:
                next_state = state
            effective = None
            recent.clear()
        else:
            effective_value = _finite_number(value, f"series[{original_index}].value")
            recent.append(effective_value)
            effective = sum(recent) / len(recent)
            if len(recent) < min_points:
                next_state = state
            elif state == "alert" and resolve_threshold is not None:
                resolve_op = {"gt": "lte", "gte": "lt", "lt": "gte", "lte": "gt"}[operator]
                next_state = "ok" if compare(effective, resolve_threshold, resolve_op) else "alert"
            else:
                next_state = "alert" if compare(effective, threshold, operator) else "ok"
        if next_state != state:
            transitions += 1
            if next_state == "alert":
                notifications += 1
            state = next_state
        output.append({"input_index": original_index, "timestamp": first(point, TIME_KEYS) if isinstance(point, dict) else None, "value": value, "window_value": effective, "state": state})
    return {
        "mode": mode,
        "evaluated_points": len(points),
        "final_state": state,
        "state_transitions": transitions,
        "alert_notifications": notifications,
        "flapping_indicator": transitions > max(2, len(points) // 3),
        "results": output,
        "policy": {"operator": operator, "threshold": threshold, "resolve_threshold": resolve_threshold, "window_points": window, "min_points": min_points, "missing_policy": missing_policy},
        "limitations": [
            "Each input point has equal weight; supply a consistent cadence/window or evaluate in a native time-series backend.",
            "Burn-rate mode treats each value as an observed bad-event ratio for that point; it does not compute event-weighted ratios.",
            "Notification count is the number of transitions into alert, not a paging system simulation.",
        ],
    }


def build_timeline(paths: list[str]) -> dict[str, Any]:
    merged = []
    for path in paths:
        for index, event in enumerate(read_records(path)):
            raw_time = first(event, TIME_KEYS)
            parsed = parse_time(raw_time)
            merged.append({
                "source": path,
                "source_index": index,
                "timestamp_original": raw_time,
                "timestamp_unix_seconds": parsed,
                "timestamp_uncertain": parsed is None,
                "event": _message(event) or str(first(event, ("event_name",), "<unnamed>")),
                "level": first(event, LEVEL_KEYS),
                "correlation_ids": {key: event[key] for key in CORRELATION_KEYS if key in event},
                "record": event,
            })
    merged.sort(key=lambda item: (item["timestamp_unix_seconds"] is None, item["timestamp_unix_seconds"] or 0, item["source"], item["source_index"]))
    return {
        "event_count": len(merged),
        "events": merged,
        "uncertain_timestamp_count": sum(1 for item in merged if item["timestamp_uncertain"]),
        "limitations": ["Ordering uses parsed timestamps when available; unsynchronized clocks and unknown timezones can misorder causal events.", "Original event and source are preserved; no causal relationship is inferred."],
    }


def assess_observability(data: dict[str, Any]) -> dict[str, Any]:
    system = data.get("system", data)
    questions = system.get("questions", [])
    existing = system.get("existing_signals", system.get("signals", {}))
    available = {str(key): value for key, value in existing.items()} if isinstance(existing, dict) else {}
    gaps, covered = [], []
    for index, question in enumerate(questions):
        if isinstance(question, str):
            question = {"question": question}
        if not isinstance(question, dict):
            continue
        label = str(question.get("question", f"question_{index + 1}"))
        evidence = question.get("available_evidence", question.get("signals", []))
        if isinstance(evidence, str):
            evidence = [evidence]
        unanswered = question.get("unanswered", not bool(evidence))
        item = {"question": label, "available_evidence": evidence, "criticality": question.get("criticality")}
        if unanswered:
            item["smallest_next_step"] = question.get("smallest_next_step", "Confirm which existing application, runtime, or platform signal can answer this before adding infrastructure.")
            item["status"] = "gap_or_unknown"
            gaps.append(item)
        else:
            item["status"] = "covered_as_reported"
            covered.append(item)
    unknowns = system.get("unknowns", [])
    recommendation_guard = "No vendor/tool recommendation is inferred from application type or missing inventory."
    return {
        "system_context": {
            "architecture": system.get("architecture", system.get("type")),
            "criticality": system.get("criticality"),
            "scale": system.get("scale"),
            "resource_limits": system.get("resource_limits", {}),
            "operational_capacity": system.get("operational_capacity"),
        },
        "existing_signals_as_reported": available,
        "covered_questions": covered,
        "gaps_or_unknowns": gaps,
        "unknowns_to_resolve": unknowns,
        "optional_alternatives": system.get("alternatives_considered", []),
        "cost_inputs_needed": system.get("cost_inputs_needed", []),
        "validation_criteria": system.get("validation_criteria", []),
        "resources_not_justified_by_this_input": ["Dedicated collectors, storage, dashboards, alerting services, and commercial platforms unless a concrete unresolved requirement demonstrates the need."],
        "decision_note": recommendation_guard,
        "limitations": ["This tool does not inspect source code, hosting configuration, or live telemetry.", "A declared signal is treated as reported, not independently verified.", "No maturity score is produced; missing input is unknown, not proof of missing capability."],
    }


def audit_instrumentation(data: dict[str, Any]) -> dict[str, Any]:
    operations = data.get("operations", data.get("flows", []))
    dependencies = data.get("dependencies", [])
    if not isinstance(operations, list) or not isinstance(dependencies, list):
        raise InputError("coverage input requires operations[] and dependencies[]")
    operation_results = []
    for index, operation in enumerate(operations):
        if isinstance(operation, str):
            operation = {"name": operation}
        if not isinstance(operation, dict):
            continue
        name = str(operation.get("name", f"operation_{index + 1}"))
        signals = operation.get("signals", {})
        if not isinstance(signals, dict):
            signals = {}
        checks = {
            "success_or_terminal_outcome": "outcome" in signals,
            "failure_reason_or_class": "failure" in signals,
            "duration_or_progress": "duration" in signals or "progress" in signals,
            "correlation_across_steps": "correlation" in signals,
            "health_or_stuck_detection": "health" in signals or "stuck_detection" in signals,
        }
        missing = [key for key, present in checks.items() if not present]
        operation_results.append({
            "operation": name,
            "criticality": operation.get("criticality"),
            "reported_signals": signals,
            "potential_gaps": missing,
            "status": "review_gaps" if missing else "reported_covered",
        })
    dependency_results = []
    for index, dependency in enumerate(dependencies):
        if isinstance(dependency, str):
            dependency = {"name": dependency}
        if not isinstance(dependency, dict):
            continue
        name = str(dependency.get("name", f"dependency_{index + 1}"))
        signals = dependency.get("signals", {})
        if not isinstance(signals, dict):
            signals = {}
        required = {"latency_or_timeout", "failure", "retry_or_fallback"}
        missing = sorted(required - set(signals))
        dependency_results.append({
            "dependency": name,
            "criticality": dependency.get("criticality"),
            "reported_signals": signals,
            "potential_gaps": missing,
            "status": "review_gaps" if missing else "reported_covered",
        })
    return {
        "operations_reviewed": len(operation_results),
        "dependencies_reviewed": len(dependency_results),
        "operations": operation_results,
        "dependencies": dependency_results,
        "heuristic_notice": "This is an inventory checklist, not source-code inspection or a coverage percentage. A missing field means unknown until verified; it does not prove missing instrumentation.",
        "prioritization": "Review gaps first for critical user/business flows and dependencies; add only signals tied to an unanswered operational question.",
    }


def _load_json_or_records(path: str) -> Any:
    raw = read_text(path)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        rows = []
        for index, line in enumerate(raw.splitlines(), 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise InputError(f"{path}:{index}: expected JSON or JSON Lines ({exc})") from exc
        return rows


def run_command(args: argparse.Namespace) -> dict[str, Any]:
    if args.command == "logs":
        return analyze_logs(read_records(args.input), args.top)
    if args.command == "audit-logs":
        return audit_logs(read_records(args.input))
    if args.command == "cost":
        data = read_json(args.input)
        if not isinstance(data, dict):
            raise InputError("cost input must be a JSON object")
        return estimate_cost(data)
    if args.command == "cardinality":
        dims = [name.strip() for name in args.dimensions.split(",") if name.strip()] if args.dimensions else None
        return analyze_cardinality(_load_json_or_records(args.input), dims)
    if args.command == "slo":
        data = read_json(args.input)
        if not isinstance(data, dict):
            raise InputError("slo input must be a JSON object")
        return calculate_slo(data)
    if args.command == "traces":
        return analyze_traces(_load_json_or_records(args.input))
    if args.command == "alerts":
        data = read_json(args.input)
        if not isinstance(data, dict):
            raise InputError("alerts input must be a JSON object")
        return evaluate_alerts(data)
    if args.command == "timeline":
        return build_timeline(args.inputs)
    if args.command == "assess":
        data = read_json(args.input)
        if not isinstance(data, dict):
            raise InputError("assess input must be a JSON object")
        return assess_observability(data)
    if args.command == "coverage":
        data = read_json(args.input)
        if not isinstance(data, dict):
            raise InputError("coverage input must be a JSON object")
        return audit_instrumentation(data)
    raise InputError(f"unknown command {args.command}")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Dependency-free local observability analysis; input stays on this machine.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("logs", "group logs, correlations, and a descriptive time split"),
        ("audit-logs", "heuristically inspect log quality and sensitive fields"),
        ("cost", "estimate telemetry volume, retention, and user-supplied prices"),
        ("cardinality", "count observed and potential metric dimension combinations"),
        ("slo", "calculate event-based SLO and error budget quantities"),
        ("traces", "analyze compact spans or common OTLP JSON span nesting"),
        ("alerts", "simulate threshold, hysteresis, missing data, or burn-rate rules"),
        ("assess", "organize declared capabilities and unanswered questions without scoring"),
        ("coverage", "heuristically inventory reported flow and dependency signals"),
    ):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("input", nargs="?", default="-", help="JSON, JSON Lines, or stdin (default: stdin)")
        if name == "logs":
            command.add_argument("--top", type=int, default=20, help="number of signatures to show")
        if name == "cardinality":
            command.add_argument("--dimensions", help="comma-separated dimension names for JSON Lines input")
    timeline = sub.add_parser("timeline", help="merge timestamped events from one or more local files")
    timeline.add_argument("inputs", nargs="+", help="JSON, JSON Lines, or text log files")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = make_parser()
    args = parser.parse_args(argv)
    try:
        if getattr(args, "top", 1) < 1:
            raise InputError("--top must be at least 1")
        result = run_command(args)
    except (InputError, ValueError, KeyError, TypeError) as exc:
        print(f"obs-kit: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
