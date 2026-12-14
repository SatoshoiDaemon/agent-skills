#!/usr/bin/env python3
"""Small, dependency-free helpers for reproducible performance investigations."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import ipaddress
import json
import math
import os
import platform
import random
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Iterable

VERSION = "1.0"
MAX_LOAD_DURATION = 120.0
MAX_LOAD_REQUESTS = 5000
MAX_LOAD_RATE = 100.0
MAX_LOAD_CONCURRENCY = 50
MAX_LOAD_TIMEOUT = 10.0
SECRET_FLAG = re.compile(r"(?i)(?:password|passwd|token|secret|api[-_]?key|access[-_]?key|client[-_]?secret)")


def safe_command_argv(command: list[str]) -> list[str]:
    """Redact common credential flags before persisting a benchmark command."""
    safe = []
    redact_next = False
    for arg in command:
        if redact_next:
            safe.append("[REDACTED]")
            redact_next = False
            continue
        if re.match(r"(?i)^\w+://", arg):
            sanitized = re.sub(r"(?i)(\w+://)[^/@\s]+@", r"\1[REDACTED]@", arg)
            sanitized = re.sub(r"(?i)([?&](?:password|passwd|token|secret|api[-_]?key|access[-_]?key|client[-_]?secret)=)[^&\s]+",
                               r"\1[REDACTED]", sanitized)
            safe.append(sanitized)
            continue
        if "=" in arg:
            key, _ = arg.split("=", 1)
            if SECRET_FLAG.search(key):
                safe.append(key + "=[REDACTED]")
                continue
        if arg.startswith("-") and SECRET_FLAG.search(arg):
            safe.append(arg)
            redact_next = True
            continue
        sanitized = re.sub(r"(?i)(\w+://)[^/@\s]+@", r"\1[REDACTED]@", arg)
        sanitized = re.sub(r"(?i)([?&](?:password|passwd|token|secret|api[-_]?key|access[-_]?key|client[-_]?secret)=)[^&\s]+",
                           r"\1[REDACTED]", sanitized)
        safe.append(sanitized)
    if redact_next:
        safe.append("[REDACTED]")
    return safe


def percentile(values: list[float], q: float) -> float:
    """Linear-interpolated quantile for q in [0, 1]."""
    if not values:
        raise ValueError("at least one sample is required")
    if not 0 <= q <= 1:
        raise ValueError("quantile must be between 0 and 1")
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    low = math.floor(pos)
    high = math.ceil(pos)
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def summarize(values: list[float]) -> dict[str, Any]:
    if not values:
        raise ValueError("at least one sample is required")
    result: dict[str, Any] = {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": statistics.fmean(values),
        "median": percentile(values, 0.5),
        "stdev_sample": statistics.stdev(values) if len(values) > 1 else 0.0,
    }
    result["percentiles"] = {
        "p50": percentile(values, 0.50),
        "p90": percentile(values, 0.90),
        "p95": percentile(values, 0.95),
        "p99": percentile(values, 0.99),
        "p99_9": percentile(values, 0.999),
    }
    return result


def sufficiency_notes(count: int) -> list[str]:
    notes = []
    if count < 200:
        notes.append("Fewer than 200 observations: tail percentiles are highly unstable.")
    if count < 1000:
        notes.append("Fewer than 1,000 observations: p99 has fewer than about 10 expected tail observations.")
    if count < 10000:
        notes.append("Fewer than 10,000 observations: p99.9 has fewer than about 10 expected tail observations.")
    return notes


def latency_report(samples_seconds: list[float]) -> dict[str, Any]:
    if any(not math.isfinite(x) or x < 0 for x in samples_seconds):
        raise ValueError("latencies must be finite and non-negative")
    stats = summarize(samples_seconds)
    p = stats["percentiles"]
    return {
        "schema_version": VERSION,
        "kind": "latency-analysis",
        "unit": "seconds",
        **stats,
        "tail_amplification_p99_over_p50": (p["p99"] / p["p50"]) if p["p50"] else None,
        "sample_sufficiency_notes": sufficiency_notes(len(samples_seconds)),
        "histogram": histogram(samples_seconds, 10),
        "method_notes": ["Percentiles use linear interpolation on the sorted samples.",
                         "This tool cannot correct coordinated omission in samples collected elsewhere."],
    }


def histogram(values: list[float], bins: int) -> list[dict[str, float | int]]:
    if bins < 1:
        raise ValueError("bins must be positive")
    lo, hi = min(values), max(values)
    if lo == hi:
        return [{"lower": lo, "upper": hi, "count": len(values)}]
    width = (hi - lo) / bins
    counts = [0] * bins
    for value in values:
        index = min(bins - 1, int((value - lo) / width))
        counts[index] += 1
    return [{"lower": lo + i * width, "upper": lo + (i + 1) * width, "count": counts[i]}
            for i in range(bins)]


def bootstrap_median_difference_ci(
    baseline: list[float], candidate: list[float], *, iterations: int = 2000,
    confidence: float = 0.95, seed: int = 17,
) -> tuple[float, float]:
    if not baseline or not candidate:
        raise ValueError("both samples must be non-empty")
    if iterations < 100:
        raise ValueError("use at least 100 bootstrap iterations")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1")
    rng = random.Random(seed)
    diffs = []
    for _ in range(iterations):
        b = [baseline[rng.randrange(len(baseline))] for _ in baseline]
        c = [candidate[rng.randrange(len(candidate))] for _ in candidate]
        diffs.append(percentile(c, 0.5) - percentile(b, 0.5))
    alpha = (1 - confidence) / 2
    return percentile(diffs, alpha), percentile(diffs, 1 - alpha)


def compare_samples(
    baseline: list[float], candidate: list[float], *, min_change_pct: float = 3.0,
    direction: str = "lower", iterations: int = 2000, seed: int = 17,
) -> dict[str, Any]:
    if not baseline or not candidate:
        raise ValueError("both baseline and candidate require at least one sample")
    if any(not math.isfinite(x) or x < 0 for x in baseline + candidate):
        raise ValueError("samples must be finite and non-negative")
    if direction not in ("lower", "higher"):
        raise ValueError("direction must be lower or higher")
    if not math.isfinite(min_change_pct) or min_change_pct < 0:
        raise ValueError("minimum practical change percent must be finite and non-negative")
    b_med, c_med = percentile(baseline, 0.5), percentile(candidate, 0.5)
    delta_pct = ((c_med / b_med) - 1) * 100 if b_med else None
    ci_low, ci_high = bootstrap_median_difference_ci(
        baseline, candidate, iterations=iterations, seed=seed
    )
    if direction == "higher":
        ci_low, ci_high = -ci_high, -ci_low
    threshold = abs(b_med) * min_change_pct / 100
    if ci_high < -threshold:
        verdict = "improved"
    elif ci_low > threshold:
        verdict = "regressed"
    else:
        verdict = "inconclusive"
    b_sd = statistics.stdev(baseline) if len(baseline) > 1 else 0.0
    c_sd = statistics.stdev(candidate) if len(candidate) > 1 else 0.0
    pooled_den = ((len(baseline) - 1) * b_sd**2 + (len(candidate) - 1) * c_sd**2)
    pooled_den /= max(1, len(baseline) + len(candidate) - 2)
    pooled_sd = math.sqrt(pooled_den)
    effect_size = ((statistics.fmean(candidate) - statistics.fmean(baseline)) / pooled_sd
                   if pooled_sd else None)
    if direction == "higher" and effect_size is not None:
        effect_size = -effect_size
    if direction == "higher":
        speedup = c_med / b_med if b_med else None
    else:
        speedup = b_med / c_med if c_med else None
    return {
        "schema_version": VERSION,
        "kind": "benchmark-comparison",
        "direction": direction,
        "baseline": summarize(baseline),
        "candidate": summarize(candidate),
        "median_change_absolute": c_med - b_med,
        "median_change_percent_raw": delta_pct,
        "speedup_candidate_over_baseline": speedup,
        "oriented_median_change_ci_95": {"low": ci_low, "high": ci_high},
        "minimum_practical_change_percent": min_change_pct,
        "effect_size_cohens_d_oriented": effect_size,
        "verdict": verdict,
        "sample_sufficiency_notes": sufficiency_notes(min(len(baseline), len(candidate))),
        "method_notes": [
            "Independent percentile bootstrap for the median difference; paired designs need paired analysis.",
            "The interval is descriptive and assumes samples are exchangeable within each run.",
            "Practical thresholds are a decision rule, not proof of causation or a universal threshold.",
            "Cohen's d is null when the pooled sample standard deviation is zero.",
        ],
    }


def read_json(path: str | Path) -> Any:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(data: Any, path: str | None = None) -> None:
    rendered = json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path:
        Path(path).write_text(rendered, encoding="utf-8")
    print(rendered, end="")


def samples_from(data: Any) -> list[float]:
    if isinstance(data, list):
        return [float(x) for x in data]
    for key in ("samples_seconds", "latencies_seconds", "samples", "latencies"):
        if key in data:
            return [float(x) for x in data[key]]
    if "values" in data:
        return [float(x) for x in data["values"]]
    raise ValueError("expected a list or an object with samples_seconds, latencies_seconds, samples, or values")


def read_samples(path: str) -> list[float]:
    if path.lower().endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as file:
            rows = csv.DictReader(file)
            if not rows.fieldnames or "latency_seconds" not in rows.fieldnames:
                raise ValueError("CSV must have a latency_seconds column")
            return [float(row["latency_seconds"]) for row in rows]
    return samples_from(read_json(path))


def available_memory_bytes() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    try:
        import os as _os
        pages = _os.sysconf("SC_PHYS_PAGES")
        page_size = _os.sysconf("SC_PAGE_SIZE")
        return int(pages * page_size)
    except (ValueError, OSError, AttributeError):
        return None


def read_small(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def cpu_model() -> str | None:
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lower().startswith(("model name", "hardware", "processor name")) and ":" in line:
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def cgroup_limits() -> dict[str, Any]:
    limits: dict[str, Any] = {}
    v2 = Path("/sys/fs/cgroup")
    mem_max = read_small(str(v2 / "memory.max"))
    cpu_max = read_small(str(v2 / "cpu.max"))
    if mem_max or cpu_max:
        if mem_max and mem_max != "max":
            try:
                limits["memory_limit_bytes"] = int(mem_max)
            except ValueError:
                pass
        if cpu_max:
            parts = cpu_max.split()
            if len(parts) == 2 and parts[0] != "max":
                try:
                    limits["cpu_quota_cores"] = int(parts[0]) / int(parts[1])
                except (ValueError, ZeroDivisionError):
                    pass
        limits["cgroup_version"] = 2
        return limits
    for path, key in (("/sys/fs/cgroup/memory/memory.limit_in_bytes", "memory_limit_bytes"),
                      ("/sys/fs/cgroup/cpu/cpu.cfs_quota_us", "cpu_quota_us"),
                      ("/sys/fs/cgroup/cpu/cpu.cfs_period_us", "cpu_period_us")):
        value = read_small(path)
        if value:
            try:
                limits[key] = int(value)
            except ValueError:
                pass
    if "cpu_quota_us" in limits and limits.get("cpu_period_us", 0):
        limits["cpu_quota_cores"] = limits["cpu_quota_us"] / limits["cpu_period_us"]
    if limits:
        limits["cgroup_version"] = 1
    return limits


def command_version(name: str, args: list[str]) -> dict[str, Any]:
    path = shutil.which(name)
    if not path:
        return {"available": False}
    try:
        p = subprocess.run([path, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, timeout=2, check=False)
        version = (p.stdout or "").strip().splitlines()
        return {"available": True, "path": path, "version_line": version[0][:240] if version else None,
                "returncode": p.returncode}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": True, "path": path, "version_error": type(exc).__name__}


def inspect_environment() -> dict[str, Any]:
    try:
        affinity = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = os.cpu_count()
    runtimes = {"python": {"available": True, "path": sys.executable,
                            "version_line": f"Python {platform.python_version()}"}}
    runtimes.update({name: command_version(name, args) for name, args in {
        "node": ["--version"], "java": ["-version"], "rustc": ["--version"],
        "go": ["version"], "dotnet": ["--version"],
    }.items()})
    return {
        "captured_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "os": platform.system(),
        "os_release": platform.release(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "cpu_model": cpu_model(),
        "logical_cpus_os": os.cpu_count(),
        "cpus_available_to_process": affinity,
        "physical_memory_bytes": available_memory_bytes(),
        "container_limits": cgroup_limits(),
        "runtimes": runtimes,
        "profilers_available": {name: bool(shutil.which(name)) for name in (
            "perf", "bpftrace", "valgrind", "heaptrack", "py-spy", "scalene", "k6", "wrk", "hyperfine")},
        "collection_note": "No environment variables, credentials, process arguments, or hostnames are collected.",
    }


def run_benchmark(command: list[str], warmup: int, runs: int, timeout: float) -> dict[str, Any]:
    if not command:
        raise ValueError("provide a command after --")
    if warmup < 0 or runs < 1 or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("warmup must be >= 0, runs >= 1, and timeout > 0")
    started_at_utc = dt.datetime.now(dt.timezone.utc).isoformat()
    samples, failures, warmup_failures, measured_failures = [], [], [], []
    usage_before = usage_after = None
    try:
        import resource
        usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    except (ImportError, AttributeError):
        resource = None  # type: ignore[assignment]
    def invoke(index: int, phase: str) -> tuple[float | None, str | None, int | None]:
        started = time.perf_counter()
        try:
            completed = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, timeout=timeout, check=False, shell=False)
            elapsed = time.perf_counter() - started
            if completed.returncode:
                return elapsed, f"{phase} run {index}: exit code {completed.returncode}", completed.returncode
            return elapsed, None, completed.returncode
        except subprocess.TimeoutExpired:
            return None, f"{phase} run {index}: timed out after {timeout:g}s", None
        except OSError as exc:
            return None, f"{phase} run {index}: {type(exc).__name__}: {exc}", None

    for i in range(warmup):
        _, failure, _ = invoke(i + 1, "warmup")
        if failure:
            warmup_failures.append(failure)
            failures.append(failure)
    for i in range(runs):
        elapsed, failure, _ = invoke(i + 1, "measured")
        if elapsed is not None:
            samples.append(elapsed)
        if failure:
            measured_failures.append(failure)
            failures.append(failure)
    resource_summary: dict[str, Any] = {"available": False}
    try:
        usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
        if usage_before is not None:
            resource_summary = {
                "available": True,
                "child_user_cpu_seconds_total_delta": usage_after.ru_utime - usage_before.ru_utime,
                "child_system_cpu_seconds_total_delta": usage_after.ru_stime - usage_before.ru_stime,
                "child_max_rss_platform_units_high_water": usage_after.ru_maxrss,
                "max_rss_is_process_high_water_not_per_sample": True,
            }
    except (NameError, AttributeError):
        pass
    report: dict[str, Any] = {
        "schema_version": VERSION,
        "kind": "command-benchmark",
        "started_at_utc": started_at_utc,
        "command_argv": safe_command_argv(command),
        "warmup_requested": warmup,
        "runs_requested": runs,
        "runs_succeeded": len(samples),
        "runs_failed": len(measured_failures),
        "warmup_failures": len(warmup_failures),
        "samples_seconds": samples,
        "failures": failures,
        "resources": resource_summary,
        "environment": inspect_environment(),
        "measurement_notes": ["Each run starts a fresh child process; startup time is included.",
                              "Output is discarded. Commands are executed without a shell.",
                              "Warmup failures are reported but do not stop measured runs.",
                              "Common credential flags and URL user-info are redacted in the saved argv; check other arguments before sharing."],
    }
    if samples:
        report["summary"] = summarize(samples)
    return report


def _profile_rows(stacks: list[tuple[list[str], float]], source: str) -> dict[str, Any]:
    inclusive: dict[str, float] = {}
    exclusive: dict[str, float] = {}
    path_weights: dict[tuple[str, ...], float] = {}
    total = 0.0
    for stack, weight in stacks:
        total += weight
        path = tuple(stack)
        path_weights[path] = path_weights.get(path, 0.0) + weight
        for frame in dict.fromkeys(stack):
            inclusive[frame] = inclusive.get(frame, 0.0) + weight
        if stack:
            exclusive[stack[-1]] = exclusive.get(stack[-1], 0.0) + weight
    names = set(inclusive) | set(exclusive)
    rows = [{"function": name, "inclusive_samples": inclusive.get(name, 0.0),
             "exclusive_samples": exclusive.get(name, 0.0),
             "inclusive_percent": (inclusive.get(name, 0.0) / total * 100) if total else 0.0,
             "exclusive_percent": (exclusive.get(name, 0.0) / total * 100) if total else 0.0}
            for name in names]
    rows.sort(key=lambda x: (-x["exclusive_samples"], -x["inclusive_samples"], x["function"]))
    paths = [{"stack": list(path), "weighted_samples": weight,
              "percent": (weight / total * 100) if total else 0.0}
             for path, weight in path_weights.items()]
    paths.sort(key=lambda row: (-row["weighted_samples"], row["stack"]))
    return {
        "schema_version": VERSION,
        "kind": "profile-analysis",
        "source_format": source,
        "total_weighted_samples": total,
        "functions": rows[:100],
        "top_sampled_paths": paths[:50],
        "interpretation_notes": [
            "Inclusive cost counts samples whose stack contains the frame; exclusive cost counts leaf samples.",
            "Sampling is statistical and biased by profiler settings and workload; hotspots are investigation leads, not causal proof.",
        ],
    }


def parse_folded(text: str) -> dict[str, Any]:
    stacks = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            stack_text, weight_text = line.rsplit(" ", 1)
            weight = float(weight_text)
        except ValueError as exc:
            raise ValueError(f"invalid folded stack at line {line_no}") from exc
        if not math.isfinite(weight) or weight < 0:
            raise ValueError(f"invalid sample weight at line {line_no}")
        stacks.append(([frame for frame in stack_text.split(";") if frame], weight))
    if not stacks:
        raise ValueError("no folded stack samples found")
    return _profile_rows(stacks, "folded-stacks")


def parse_speedscope(data: dict[str, Any]) -> dict[str, Any]:
    frames = data.get("shared", {}).get("frames", [])
    stacks: list[tuple[list[str], float]] = []
    for profile in data.get("profiles", []):
        if profile.get("type") != "sampled":
            continue
        samples = profile.get("samples", [])
        weights = profile.get("weights", [1] * len(samples))
        for sample, weight in zip(samples, weights):
            try:
                stack = [str(frames[int(index)].get("name", "<unknown>")) for index in sample]
                numeric_weight = float(weight)
            except (IndexError, TypeError, ValueError) as exc:
                raise ValueError("invalid sampled speedscope profile") from exc
            if not math.isfinite(numeric_weight) or numeric_weight < 0:
                raise ValueError("speedscope weights must be finite and non-negative")
            stacks.append((stack, numeric_weight))
    if not stacks:
        raise ValueError("no supported sampled speedscope profile found")
    report = _profile_rows(stacks, "speedscope-sampled")
    report["format_note"] = "Evented speedscope profiles are not supported by this analyzer."
    return report


def parse_v8_profile(data: dict[str, Any]) -> dict[str, Any]:
    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("V8 CPU profile must contain a non-empty nodes array")
    parents: dict[int, int] = {}
    names: dict[int, str] = {}
    for node in nodes:
        node_id = int(node["id"])
        frame = node.get("callFrame", {})
        label = frame.get("functionName") or frame.get("url") or "(anonymous)"
        url = frame.get("url")
        line = frame.get("lineNumber")
        names[node_id] = f"{label} ({url}:{line})" if url and line is not None else str(label)
        for child in node.get("children", []):
            parents[int(child)] = node_id
    samples = data.get("samples")
    deltas = data.get("timeDeltas")
    stacks = []
    if isinstance(samples, list) and samples:
        if deltas and len(deltas) != len(samples):
            raise ValueError("V8 timeDeltas length must match samples")
        for i, sample_id in enumerate(samples):
            stack_ids, current, seen = [], int(sample_id), set()
            while current in names and current not in seen:
                seen.add(current)
                stack_ids.append(current)
                if current not in parents:
                    break
                current = parents[current]
            stack = [names[n] for n in reversed(stack_ids)]
            weight = float(deltas[i]) if deltas else 1.0
            stacks.append((stack, weight))
    else:
        for node in nodes:
            weight = float(node.get("hitCount", 0) or 0)
            if weight > 0:
                stacks.append(([names[int(node["id"])],], weight))
    if not stacks:
        raise ValueError("V8 profile contains no samples or hit counts")
    report = _profile_rows(stacks, "v8-cpuprofile")
    report["time_unit"] = "V8 timeDeltas (microseconds)" if deltas else "sample count"
    return report


def parse_chrome_trace(data: dict[str, Any]) -> dict[str, Any]:
    events = data.get("traceEvents")
    if not isinstance(events, list):
        raise ValueError("Chrome trace must contain traceEvents")
    totals: dict[str, float] = {}
    counts: dict[str, int] = {}
    ignored = 0
    for event in events:
        if event.get("ph") != "X" or "dur" not in event:
            ignored += 1
            continue
        label = str(event.get("name", "(unnamed)"))
        duration_ms = float(event["dur"]) / 1000.0
        totals[label] = totals.get(label, 0.0) + duration_ms
        counts[label] = counts.get(label, 0) + 1
    rows = [{"event": name, "duration_ms_sum": total, "count": counts[name]}
            for name, total in totals.items()]
    rows.sort(key=lambda row: -row["duration_ms_sum"])
    if not rows:
        raise ValueError("trace has no complete-duration (ph=X) events")
    return {"schema_version": VERSION, "kind": "profile-analysis", "source_format": "chrome-trace-X",
            "events": rows[:100], "ignored_event_count": ignored,
            "interpretation_notes": ["Durations are summed by event name and may overlap when spans nest.",
                                     "This is not an exclusive-cost call tree and does not establish causality."]}


def analyze_profile(path: str, fmt: str = "auto") -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    if fmt == "auto":
        fmt = "folded" if Path(path).suffix.lower() in (".folded", ".collapsed", ".txt") else "json"
    if fmt == "folded":
        return parse_folded(text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON profile: {exc}") from exc
    if fmt == "speedscope" or (fmt == "json" and "profiles" in data and "shared" in data):
        return parse_speedscope(data)
    if fmt == "v8" or (fmt == "json" and "nodes" in data and "startTime" in data):
        return parse_v8_profile(data)
    if fmt == "chrome-trace" or (fmt == "json" and "traceEvents" in data):
        return parse_chrome_trace(data)
    raise ValueError("unsupported format; use folded stacks, Speedscope sampled JSON, V8 .cpuprofile, or Chrome trace ph=X events")


def analyze_memory_series(path: str) -> dict[str, Any]:
    points = []
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required = {"time_seconds", "rss_bytes"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("memory CSV requires time_seconds,rss_bytes columns")
        for row in reader:
            points.append((float(row["time_seconds"]), float(row["rss_bytes"]),
                           float(row["allocated_bytes"]) if row.get("allocated_bytes") else None))
    if len(points) < 2:
        raise ValueError("at least two memory samples are required")
    times = [point[0] for point in points]
    rss = [point[1] for point in points]
    if any(not math.isfinite(v) for v in times + rss) or any(v < 0 for v in rss) or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("times must be finite and strictly increasing; RSS must be finite")
    mean_t, mean_r = statistics.fmean(times), statistics.fmean(rss)
    variance = sum((t - mean_t) ** 2 for t in times)
    slope = sum((t - mean_t) * (r - mean_r) for t, r in zip(times, rss)) / variance if variance else 0.0
    allocated_points = [(point[0], point[2]) for point in points if point[2] is not None]
    allocated = [point[1] for point in allocated_points]
    if any(not math.isfinite(value) or value < 0 for value in allocated):
        raise ValueError("allocated_bytes values must be finite and non-negative")
    if any(b < a for a, b in zip(allocated, allocated[1:])):
        raise ValueError("allocated_bytes must be a cumulative, non-decreasing counter")
    allocation_interval = allocated_points[-1][0] - allocated_points[0][0] if len(allocated_points) >= 2 else 0
    gc_rows = []
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if (row.get("gc_phase") or "").strip().lower() in ("post_gc", "after_gc"):
                gc_rows.append((float(row["time_seconds"]), float(row["rss_bytes"])))
    return {
        "schema_version": VERSION,
        "kind": "memory-series-analysis",
        "sample_count": len(points),
        "duration_seconds": times[-1] - times[0],
        "first_rss_bytes": rss[0],
        "last_rss_bytes": rss[-1],
        "peak_rss_bytes": max(rss),
        "rss_delta_bytes": rss[-1] - rss[0],
        "linear_rss_slope_bytes_per_second": slope,
        "allocated_bytes_first": allocated[0] if allocated else None,
        "allocated_bytes_last": allocated[-1] if allocated else None,
        "allocation_delta_bytes": allocated[-1] - allocated[0] if len(allocated) >= 2 else None,
        "allocation_rate_bytes_per_second": ((allocated[-1] - allocated[0]) / allocation_interval
                                             if len(allocated) >= 2 and allocation_interval > 0 else None),
        "post_gc_sample_count": len(gc_rows),
        "last_post_gc_rss_bytes": gc_rows[-1][1] if gc_rows else None,
        "growth_candidate": bool(slope > 0 and rss[-1] > rss[0]),
        "interpretation_notes": ["A positive trend is a growth signal, not proof of a leak.",
                                 "RSS includes runtime, mapped pages, allocator behavior, and shared-page effects.",
                                 "Compare equivalent workload phases and observe after expected cleanup or GC."]
    }


def compare_memory_snapshots(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    def items(data: dict[str, Any]) -> dict[str, dict[str, float]]:
        out = {}
        for row in data.get("objects", []):
            name = str(row["name"])
            count, size = float(row.get("count", 0)), float(row.get("bytes", 0))
            if not name or not math.isfinite(count) or not math.isfinite(size) or count < 0 or size < 0:
                raise ValueError("memory snapshot names must be non-empty and counts/bytes finite and non-negative")
            target = out.setdefault(name, {"count": 0.0, "bytes": 0.0})
            target["count"] += count
            target["bytes"] += size
        return out
    b, c = items(baseline), items(candidate)
    rows = []
    for name in sorted(set(b) | set(c)):
        before, after = b.get(name, {"count": 0, "bytes": 0}), c.get(name, {"count": 0, "bytes": 0})
        rows.append({"name": name, "count_delta": after["count"] - before["count"],
                     "bytes_delta": after["bytes"] - before["bytes"]})
    rows.sort(key=lambda row: (-row["bytes_delta"], row["name"]))
    return {"schema_version": VERSION, "kind": "memory-snapshot-comparison", "objects": rows,
            "interpretation_notes": ["Differences identify retained-size candidates; snapshot timing and reachability matter.",
                                     "The input is a normalized census, not a parser for runtime heap snapshot formats."]}


def capacity_little(rate_per_second: float, time_seconds: float) -> dict[str, float]:
    if not all(map(math.isfinite, (rate_per_second, time_seconds))) or rate_per_second < 0 or time_seconds < 0:
        raise ValueError("rate and time must be non-negative")
    return {"average_items_in_system": rate_per_second * time_seconds,
            "arrival_rate_per_second": rate_per_second, "average_time_seconds": time_seconds}


def capacity_throughput(completed: float, duration_seconds: float) -> dict[str, float]:
    if not all(map(math.isfinite, (completed, duration_seconds))) or completed < 0 or duration_seconds <= 0:
        raise ValueError("completed work must be non-negative and duration_seconds must be positive")
    return {"throughput_per_second": completed / duration_seconds, "completed_work": completed,
            "duration_seconds": duration_seconds}


def capacity_utilization(busy_seconds: float, duration_seconds: float, workers: float) -> dict[str, float]:
    if not all(map(math.isfinite, (busy_seconds, duration_seconds, workers))) or busy_seconds < 0 or duration_seconds <= 0 or workers <= 0:
        raise ValueError("busy time must be non-negative, duration and workers positive")
    capacity_worker_seconds = duration_seconds * workers
    return {"utilization_fraction": busy_seconds / capacity_worker_seconds,
            "busy_worker_seconds": busy_seconds, "available_worker_seconds": capacity_worker_seconds,
            "note": "Values above 1 indicate inconsistent units/boundaries or a sum across more workers than supplied."}


def capacity_backlog(arrival_rate: float, service_rate: float, duration_seconds: float,
                     initial_backlog: float = 0, queue_capacity: float | None = None) -> dict[str, float]:
    values = (arrival_rate, service_rate, duration_seconds, initial_backlog)
    if (not all(map(math.isfinite, values)) or arrival_rate < 0 or service_rate < 0 or
            duration_seconds < 0 or initial_backlog < 0 or
            (queue_capacity is not None and (not math.isfinite(queue_capacity) or queue_capacity < 0))):
        raise ValueError("rates, duration, and backlog must be non-negative")
    uncapped = max(0.0, initial_backlog + (arrival_rate - service_rate) * duration_seconds)
    final = min(uncapped, queue_capacity) if queue_capacity is not None else uncapped
    rejected = max(0.0, uncapped - final)
    return {"uncapped_projected_backlog": uncapped, "final_backlog_with_cap": final,
            "rejected_or_overflow_work": rejected, "duration_seconds": duration_seconds,
            "assumption": "Constant rates over the interval; excludes burst variance, priorities, retries, and service-time distributions."}


def capacity_processing(operations: float, service_seconds_per_operation: float,
                        workers: float) -> dict[str, float]:
    if (not all(map(math.isfinite, (operations, service_seconds_per_operation, workers))) or
            operations < 0 or service_seconds_per_operation < 0 or workers < 1):
        raise ValueError("operations/service time must be non-negative and workers >= 1")
    return {"idealized_wall_seconds": operations * service_seconds_per_operation / workers,
            "total_worker_seconds": operations * service_seconds_per_operation,
            "operations": operations, "service_seconds_per_operation": service_seconds_per_operation,
            "workers": workers,
            "assumption": "Perfectly balanced independent work with no setup, queueing, synchronization, or resource bottleneck."}


def capacity_memory(base_memory_bytes: float, memory_per_worker_bytes: float,
                    workers: float) -> dict[str, float]:
    if (not all(map(math.isfinite, (base_memory_bytes, memory_per_worker_bytes, workers))) or
            min(base_memory_bytes, memory_per_worker_bytes) < 0 or workers < 0):
        raise ValueError("memory and worker counts must be non-negative")
    return {"estimated_total_memory_bytes": base_memory_bytes + memory_per_worker_bytes * workers,
            "base_memory_bytes": base_memory_bytes, "memory_per_worker_bytes": memory_per_worker_bytes,
            "workers": workers,
            "assumption": "Linear worker memory; excludes shared caches, allocator fragmentation, native buffers, and burst headroom."}


def capacity_amdahl(parallel_fraction: float, workers: float) -> dict[str, float]:
    if not all(map(math.isfinite, (parallel_fraction, workers))) or not 0 <= parallel_fraction <= 1 or workers < 1:
        raise ValueError("parallel fraction must be in [0,1] and workers >= 1")
    speedup = 1 / ((1 - parallel_fraction) + parallel_fraction / workers)
    return {"speedup": speedup, "parallel_fraction": parallel_fraction, "workers": workers,
            "assumption": "Fixed total problem size; ignores communication, imbalance, and resource contention."}


def capacity_gustafson(serial_fraction: float, workers: float) -> dict[str, float]:
    if not all(map(math.isfinite, (serial_fraction, workers))) or not 0 <= serial_fraction <= 1 or workers < 1:
        raise ValueError("serial fraction must be in [0,1] and workers >= 1")
    speedup = workers - (workers - 1) * serial_fraction
    return {"scaled_speedup": speedup, "serial_fraction": serial_fraction, "workers": workers,
            "assumption": "Scaled problem size with approximately fixed parallel execution time."}


def capacity_usl(workers: float, alpha: float, beta: float) -> dict[str, float]:
    if not all(map(math.isfinite, (workers, alpha, beta))) or workers < 1 or alpha < 0 or beta < 0:
        raise ValueError("workers >= 1; alpha and beta must be non-negative")
    capacity = workers / (1 + alpha * (workers - 1) + beta * workers * (workers - 1))
    return {"relative_capacity": capacity, "workers": workers, "alpha_contention": alpha,
            "beta_coherency": beta,
            "assumption": "USL parameters must be fitted to representative throughput data; this evaluates, not fits, the model."}


def workers_for_target(rate: float, service_seconds: float, target_utilization: float) -> dict[str, Any]:
    if (not all(map(math.isfinite, (rate, service_seconds, target_utilization))) or
            rate < 0 or service_seconds < 0 or not 0 < target_utilization <= 1):
        raise ValueError("rate/service time must be non-negative; utilization must be in (0,1]")
    offered_work = rate * service_seconds
    return {"minimum_idealized_workers": math.ceil(offered_work / target_utilization),
            "offered_work_cores": offered_work, "target_utilization": target_utilization,
            "assumptions": ["Mean service time is stable and work is evenly distributable.",
                            "Does not include queueing variance, retries, CPU throttling, or non-CPU resources."]}


def analyze_efficiency(data: dict[str, Any]) -> dict[str, Any]:
    operations = float(data["operations"])
    wall = float(data["wall_seconds"])
    cpu = float(data["cpu_seconds"]) if data.get("cpu_seconds") is not None else None
    memory = float(data["peak_memory_bytes"]) if data.get("peak_memory_bytes") is not None else None
    memory_per_operation = (float(data["memory_bytes_per_operation"])
                            if data.get("memory_bytes_per_operation") is not None else None)
    network_bytes = float(data["network_bytes"]) if data.get("network_bytes") is not None else None
    observed_values = [operations, wall] + [value for value in (cpu, memory, memory_per_operation, network_bytes) if value is not None]
    if (not all(math.isfinite(value) for value in observed_values) or operations <= 0 or wall <= 0 or
            (cpu is not None and cpu < 0) or (memory is not None and memory < 0) or
            (memory_per_operation is not None and memory_per_operation < 0) or
            (network_bytes is not None and network_bytes < 0)):
        raise ValueError("operations and wall_seconds must be positive; resource values must be non-negative")
    result = {"schema_version": VERSION, "kind": "resource-efficiency",
              "operations": operations, "wall_seconds": wall,
              "throughput_operations_per_second": operations / wall,
              "amortized_wall_seconds_per_operation": wall / operations,
              "cpu_seconds": cpu,
              "cpu_seconds_per_operation": cpu / operations if cpu is not None else None,
              "operations_per_cpu_second": operations / cpu if cpu else None,
              "peak_memory_bytes": memory,
              "memory_bytes_per_operation": memory_per_operation}
    if memory is not None and memory > 0:
        result["throughput_operations_per_peak_gibibyte"] = (operations / wall) / (memory / (1024 ** 3))
    if network_bytes is not None:
        result["network_bytes_per_operation"] = network_bytes / operations
    forecast_operations = float(data.get("forecast_operations", operations))
    if not math.isfinite(forecast_operations) or forecast_operations < 0:
        raise ValueError("forecast_operations must be finite and non-negative")
    known_cost_per_operation = 0.0
    priced_resources = 0
    if data.get("cpu_hour_price") is not None and cpu is None:
        raise ValueError("cpu_seconds is required when cpu_hour_price is supplied")
    if data.get("cpu_hour_price") is not None and cpu is not None:
        price = float(data["cpu_hour_price"])
        if not math.isfinite(price) or price < 0:
            raise ValueError("cpu_hour_price must be finite and non-negative")
        result["estimated_cpu_cost_per_operation"] = (cpu / operations) * price / 3600
        result["cpu_hour_price"] = price
        known_cost_per_operation += result["estimated_cpu_cost_per_operation"]
        result["projected_cpu_cost_for_forecast"] = result["estimated_cpu_cost_per_operation"] * forecast_operations
        priced_resources += 1
    if data.get("egress_price_per_gib") is not None:
        if network_bytes is None:
            raise ValueError("network_bytes is required when egress_price_per_gib is supplied")
        price = float(data["egress_price_per_gib"])
        if not math.isfinite(price) or price < 0:
            raise ValueError("egress_price_per_gib must be finite and non-negative")
        result["egress_price_per_gib"] = price
        result["estimated_egress_cost_per_operation"] = (network_bytes / operations) / (1024 ** 3) * price
        result["projected_egress_cost_for_forecast"] = result["estimated_egress_cost_per_operation"] * forecast_operations
        known_cost_per_operation += result["estimated_egress_cost_per_operation"]
        priced_resources += 1
    if priced_resources:
        currency = data.get("currency")
        if not isinstance(currency, str) or not currency.strip():
            raise ValueError("currency is required when resource prices are supplied")
        result["forecast_operations"] = forecast_operations
        result["cost_currency"] = currency.strip()
        result["estimated_known_variable_cost_per_operation"] = known_cost_per_operation
        result["projected_known_variable_cost_for_forecast"] = known_cost_per_operation * forecast_operations
    result["interpretation_note"] = "Compare equivalent useful work and report the full workload and environment; ratios are not cost estimates unless prices and billing units match."
    return result


def flatten_metrics(data: Any, prefix: str = "") -> dict[str, float]:
    out: dict[str, float] = {}
    if isinstance(data, dict):
        for key, value in data.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            out.update(flatten_metrics(value, name))
    elif isinstance(data, (int, float)) and not isinstance(data, bool):
        out[prefix] = float(data)
    return out


def check_budget(limits: dict[str, Any], metrics: dict[str, Any]) -> dict[str, Any]:
    flat = flatten_metrics(metrics)
    results = []
    for name, rule in limits.items():
        if name not in flat:
            results.append({"metric": name, "status": "missing", "rule": rule})
            continue
        value = flat[name]
        minimum = float(rule["min"]) if "min" in rule else None
        maximum = float(rule["max"]) if "max" in rule else None
        if ((minimum is not None and not math.isfinite(minimum)) or
                (maximum is not None and not math.isfinite(maximum)) or
                (minimum is not None and maximum is not None and minimum > maximum) or
                not math.isfinite(value)):
            results.append({"metric": name, "value": value, "status": "invalid", "rule": rule})
            continue
        ok = True
        if maximum is not None:
            ok = ok and value <= maximum
        if minimum is not None:
            ok = ok and value >= minimum
        results.append({"metric": name, "value": value, "status": "pass" if ok else "fail", "rule": rule})
    passed = all(row["status"] == "pass" for row in results)
    return {"schema_version": VERSION, "kind": "performance-budget", "passed": passed,
            "checks": results, "checked_count": len(results)}


def normalize_unit(value: float, unit: str) -> float:
    factors = {"s": 1, "ms": 1e-3, "us": 1e-6, "ns": 1e-9}
    return value * factors[unit]


def is_loopback(hostname: str) -> bool:
    if hostname.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        return False


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


def one_http_request(url: str, timeout: float) -> tuple[int | None, float, str | None]:
    started = time.perf_counter()
    request = urllib.request.Request(url, headers={"User-Agent": "software-performance-perfkit/1.0"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirectHandler())
    try:
        with opener.open(request, timeout=timeout) as response:
            response.read(4096)
            status = response.status
    except urllib.error.HTTPError as exc:
        status = exc.code
        exc.close()
    except (urllib.error.URLError, OSError) as exc:
        return None, time.perf_counter() - started, type(exc).__name__
    return status, time.perf_counter() - started, None


def run_load(args: argparse.Namespace) -> dict[str, Any]:
    parsed = urllib.parse.urlsplit(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute http:// or https:// URL")
    if parsed.username or parsed.password:
        raise ValueError("credentials in URLs are not supported")
    if not args.allow_remote and not is_loopback(parsed.hostname):
        raise ValueError("non-loopback target blocked; use --allow-remote only for an authorized isolated target")
    if not (0 < args.duration <= MAX_LOAD_DURATION):
        raise ValueError(f"duration must be > 0 and <= {MAX_LOAD_DURATION}s")
    if not (0 < args.rate <= MAX_LOAD_RATE):
        raise ValueError(f"rate must be > 0 and <= {MAX_LOAD_RATE} requests/s")
    if not (1 <= args.concurrency <= MAX_LOAD_CONCURRENCY):
        raise ValueError(f"concurrency must be between 1 and {MAX_LOAD_CONCURRENCY}")
    if not (1 <= args.max_requests <= MAX_LOAD_REQUESTS):
        raise ValueError(f"max-requests must be between 1 and {MAX_LOAD_REQUESTS}")
    if not (0 < args.timeout <= MAX_LOAD_TIMEOUT):
        raise ValueError(f"timeout must be > 0 and <= {MAX_LOAD_TIMEOUT}s")
    started_at = dt.datetime.now(dt.timezone.utc).isoformat()
    latencies: list[float] = []
    statuses: dict[str, int] = {}
    errors = 0
    skipped = 0
    offered = 0
    started = time.monotonic()
    deadline = started + args.duration
    executor = ThreadPoolExecutor(max_workers=args.concurrency)
    pending: set[Future] = set()
    if args.mode == "open-loop":
        next_arrival = started
        while next_arrival < deadline and offered < args.max_requests:
            now = time.monotonic()
            if now < next_arrival:
                time.sleep(next_arrival - now)
            done = {future for future in pending if future.done()}
            for future in done:
                pending.remove(future)
                try:
                    status, elapsed, error = future.result()
                    latencies.append(elapsed)
                    if error:
                        errors += 1
                    elif status is not None:
                        statuses[str(status)] = statuses.get(str(status), 0) + 1
                except Exception:
                    errors += 1
            if len(pending) >= args.concurrency:
                skipped += 1
            else:
                pending.add(executor.submit(one_http_request, args.url, args.timeout))
            offered += 1
            next_arrival = started + offered / args.rate
        for future in pending:
            try:
                status, elapsed, error = future.result(timeout=args.timeout + 1)
                latencies.append(elapsed)
                if error:
                    errors += 1
                elif status is not None:
                    statuses[str(status)] = statuses.get(str(status), 0) + 1
            except Exception:
                errors += 1
    else:
        lock = threading.Lock()
        issued = 0
        def worker() -> None:
            nonlocal issued, errors
            while time.monotonic() < deadline:
                with lock:
                    if issued >= args.max_requests:
                        return
                    issued += 1
                try:
                    status, elapsed, error = one_http_request(args.url, args.timeout)
                    with lock:
                        latencies.append(elapsed)
                        if error:
                            errors += 1
                        elif status is not None:
                            statuses[str(status)] = statuses.get(str(status), 0) + 1
                except Exception:
                    with lock:
                        errors += 1
        # Closed-loop workers keep one request in flight each; each worker's offered
        # rate depends on its previous response time, so this is not a fixed arrival rate.
        offered = 0
        futures = [executor.submit(worker) for _ in range(args.concurrency)]
        for future in futures:
            future.result(timeout=args.duration + args.timeout + 2)
        offered = issued
    executor.shutdown(wait=True, cancel_futures=True)
    elapsed_total = max(time.monotonic() - started, 1e-12)
    result: dict[str, Any] = {
        "schema_version": VERSION, "kind": "http-load-test", "started_at_utc": started_at,
        "mode": args.mode, "target_origin": f"{parsed.scheme}://{parsed.netloc}",
        "configured_duration_seconds": args.duration, "wall_duration_seconds": elapsed_total,
        "configured_rate_per_second": args.rate if args.mode == "open-loop" else None,
        "concurrency_limit": args.concurrency, "request_limit": args.max_requests,
        "offered_requests": offered, "started_requests": offered - skipped,
        "measured_attempts": len(latencies), "completed_requests": sum(statuses.values()), "errors": errors,
        "non_2xx_responses": sum(count for status, count in statuses.items() if not status.startswith("2")),
        "skipped_open_loop_arrivals_due_to_concurrency_cap": skipped,
        "observed_request_error_rate": ((errors + sum(count for status, count in statuses.items() if not status.startswith("2"))) /
                                         max(1, offered - skipped)),
        "observed_completion_throughput_per_second": len(latencies) / elapsed_total,
        "status_counts": statuses, "latencies_seconds": latencies,
        "safety_limits": {"max_duration_seconds": MAX_LOAD_DURATION, "max_rate_per_second": MAX_LOAD_RATE,
                          "max_concurrency": MAX_LOAD_CONCURRENCY, "max_requests": MAX_LOAD_REQUESTS,
                          "max_request_timeout_seconds": MAX_LOAD_TIMEOUT},
        "interpretation_notes": [
            "Open-loop schedules arrivals independently of completion but drops arrivals at the concurrency cap; inspect skipped count.",
            "Closed-loop workers wait for each response before issuing their next request and therefore reduce offered rate as latency rises.",
            "Client-observed latency includes network and client overhead; this small generator is not a replacement for a validated load-testing system.",
            "No coordinated-omission correction or retries are applied.",
        ],
    }
    if latencies:
        result["latency_summary"] = latency_report(latencies)
    return result


def command_bench(args: argparse.Namespace) -> int:
    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    report = run_benchmark(command, args.warmup, args.runs, args.timeout)
    write_json(report, args.output)
    return 0 if report["runs_succeeded"] and not report["runs_failed"] and not report["warmup_failures"] else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local performance investigation helpers (Python standard library only).")
    sub = parser.add_subparsers(dest="subcommand", required=True)
    sub.add_parser("inspect", help="report host, runtime, cgroup-limit, and profiler metadata")
    bench = sub.add_parser("bench", help="run a command repeatedly in fresh child processes")
    bench.add_argument("--warmup", type=int, default=1)
    bench.add_argument("--runs", type=int, default=5)
    bench.add_argument("--timeout", type=float, default=30)
    bench.add_argument("--output")
    bench.add_argument("command", nargs=argparse.REMAINDER, help="command argv after --")
    compare = sub.add_parser("compare", help="compare baseline and candidate sample JSON")
    compare.add_argument("baseline")
    compare.add_argument("candidate")
    compare.add_argument("--min-change-pct", type=float, default=3.0)
    compare.add_argument("--direction", choices=("lower", "higher"), default="lower")
    compare.add_argument("--bootstrap-iterations", type=int, default=2000)
    compare.add_argument("--seed", type=int, default=17)
    compare.add_argument("--output")
    latency = sub.add_parser("latency", help="summarize latency samples from JSON or CSV")
    latency.add_argument("input")
    latency.add_argument("--unit", choices=("s", "ms", "us", "ns"), default="s")
    latency.add_argument("--output")
    profile = sub.add_parser("profile", help="analyze supported profile formats")
    profile.add_argument("input")
    profile.add_argument("--format", choices=("auto", "folded", "speedscope", "v8", "chrome-trace"), default="auto")
    profile.add_argument("--output")
    memory = sub.add_parser("memory", help="analyze RSS CSV or normalized memory snapshots")
    memory.add_argument("input")
    memory.add_argument("--compare")
    memory.add_argument("--output")
    capacity = sub.add_parser("capacity", help="evaluate a capacity formula with explicit units")
    capacity.add_argument("model", choices=("little", "amdahl", "gustafson", "usl", "workers", "throughput", "utilization", "backlog", "processing", "memory"))
    capacity.add_argument("--rate", type=float, help="arrivals per second")
    capacity.add_argument("--time", type=float, help="seconds in system")
    capacity.add_argument("--parallel-fraction", type=float)
    capacity.add_argument("--serial-fraction", type=float)
    capacity.add_argument("--workers", type=float)
    capacity.add_argument("--alpha", type=float)
    capacity.add_argument("--beta", type=float)
    capacity.add_argument("--service-seconds", type=float)
    capacity.add_argument("--target-utilization", type=float)
    capacity.add_argument("--completed", type=float)
    capacity.add_argument("--duration", type=float)
    capacity.add_argument("--busy-seconds", type=float)
    capacity.add_argument("--arrival-rate", type=float)
    capacity.add_argument("--service-rate", type=float)
    capacity.add_argument("--initial-backlog", type=float, default=0)
    capacity.add_argument("--queue-capacity", type=float)
    capacity.add_argument("--operations", type=float)
    capacity.add_argument("--base-memory-bytes", type=float)
    capacity.add_argument("--memory-per-worker-bytes", type=float)
    capacity.add_argument("--output")
    load = sub.add_parser("load", help="run a bounded HTTP workload (loopback only by default)")
    load.add_argument("url")
    load.add_argument("--mode", choices=("open-loop", "closed-loop"), default="open-loop")
    load.add_argument("--duration", type=float, default=10)
    load.add_argument("--rate", type=float, default=1, help="open-loop request arrivals per second")
    load.add_argument("--concurrency", type=int, default=4)
    load.add_argument("--max-requests", type=int, default=1000)
    load.add_argument("--timeout", type=float, default=5)
    load.add_argument("--allow-remote", action="store_true", help="explicitly permit a non-loopback host")
    load.add_argument("--output")
    budget = sub.add_parser("budget", help="check JSON metrics against min/max limits")
    budget.add_argument("limits")
    budget.add_argument("metrics")
    budget.add_argument("--output")
    efficiency = sub.add_parser("efficiency", help="calculate resources and cost per unit of useful work")
    efficiency.add_argument("input", help="JSON with operations, wall_seconds, optional cpu_seconds, peak_memory_bytes, cpu_hour_price")
    efficiency.add_argument("--output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.subcommand == "inspect":
            write_json(inspect_environment())
            return 0
        if args.subcommand == "bench":
            return command_bench(args)
        if args.subcommand == "compare":
            result = compare_samples(read_samples(args.baseline), read_samples(args.candidate),
                                    min_change_pct=args.min_change_pct, direction=args.direction,
                                    iterations=args.bootstrap_iterations, seed=args.seed)
            write_json(result, args.output)
            return 2 if result["verdict"] == "regressed" else 0
        if args.subcommand == "latency":
            if args.input.lower().endswith(".csv") and args.unit != "s":
                raise ValueError("CSV input uses the latency_seconds column; choose --unit s")
            values = ([normalize_unit(value, args.unit) for value in read_samples(args.input)]
                      if not args.input.lower().endswith(".csv") else read_samples(args.input))
            write_json(latency_report(values), args.output)
            return 0
        if args.subcommand == "profile":
            write_json(analyze_profile(args.input, args.format), args.output)
            return 0
        if args.subcommand == "memory":
            if args.compare:
                write_json(compare_memory_snapshots(read_json(args.input), read_json(args.compare)), args.output)
            else:
                write_json(analyze_memory_series(args.input), args.output)
            return 0
        if args.subcommand == "capacity":
            if args.model == "little" and args.rate is not None and args.time is not None:
                result = capacity_little(args.rate, args.time)
            elif args.model == "amdahl" and args.parallel_fraction is not None and args.workers is not None:
                result = capacity_amdahl(args.parallel_fraction, args.workers)
            elif args.model == "gustafson" and args.serial_fraction is not None and args.workers is not None:
                result = capacity_gustafson(args.serial_fraction, args.workers)
            elif args.model == "usl" and args.workers is not None and args.alpha is not None and args.beta is not None:
                result = capacity_usl(args.workers, args.alpha, args.beta)
            elif args.model == "workers" and args.rate is not None and args.service_seconds is not None and args.target_utilization is not None:
                result = workers_for_target(args.rate, args.service_seconds, args.target_utilization)
            elif args.model == "throughput" and args.completed is not None and args.duration is not None:
                result = capacity_throughput(args.completed, args.duration)
            elif args.model == "utilization" and args.busy_seconds is not None and args.duration is not None and args.workers is not None:
                result = capacity_utilization(args.busy_seconds, args.duration, args.workers)
            elif args.model == "backlog" and args.arrival_rate is not None and args.service_rate is not None and args.duration is not None:
                result = capacity_backlog(args.arrival_rate, args.service_rate, args.duration,
                                          args.initial_backlog, args.queue_capacity)
            elif args.model == "processing" and args.operations is not None and args.service_seconds is not None and args.workers is not None:
                result = capacity_processing(args.operations, args.service_seconds, args.workers)
            elif args.model == "memory" and args.base_memory_bytes is not None and args.memory_per_worker_bytes is not None and args.workers is not None:
                result = capacity_memory(args.base_memory_bytes, args.memory_per_worker_bytes, args.workers)
            else:
                parser.error("missing model arguments; see capacity --help")
                return 2
            result = {"schema_version": VERSION, "kind": "capacity-calculation", "model": args.model,
                      "inputs": vars(args), "result": result}
            write_json(result, args.output)
            return 0
        if args.subcommand == "load":
            report = run_load(args)
            write_json(report, args.output)
            return 0 if not report["errors"] and not report["non_2xx_responses"] else 2
        if args.subcommand == "budget":
            result = check_budget(read_json(args.limits), read_json(args.metrics))
            write_json(result, args.output)
            return 0 if result["passed"] else 2
        if args.subcommand == "efficiency":
            write_json(analyze_efficiency(read_json(args.input)), args.output)
            return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"perfkit: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
