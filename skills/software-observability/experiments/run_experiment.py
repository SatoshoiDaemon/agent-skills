#!/usr/bin/env python3
"""Reproducible, local simulations for the software-observability skill."""

import argparse
import io
import json
import queue
import random
import statistics
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import obs_kit  # noqa: E402


def logging_experiment(count, repeats, sink_delay_us):
    event = {"timestamp": "2026-01-01T00:00:00Z", "level": "info", "event": "request.completed", "operation": "GET /items", "duration_ms": 14, "request_id": "req-example"}
    text = 'level=info event=request.completed operation="GET /items" duration_ms=14'
    samples = {"text_formatting": [], "json_structured_serialization": []}
    sizes = {"text_formatting": len(text.encode()), "json_structured_serialization": len(json.dumps(event, separators=(",", ":")).encode())}
    for _ in range(repeats):
        start = time.perf_counter()
        text_sink = []
        for _ in range(count):
            text_sink.append(text)
        _ = "\n".join(text_sink)
        samples["text_formatting"].append(time.perf_counter() - start)

        start = time.perf_counter()
        json_sink = []
        for _ in range(count):
            json_sink.append(json.dumps(event, separators=(",", ":")))
        _ = "\n".join(json_sink)
        samples["json_structured_serialization"].append(time.perf_counter() - start)
    sink_delay = sink_delay_us / 1_000_000
    sync_start = time.perf_counter()
    sync_sink = io.StringIO()
    for _ in range(count):
        sync_sink.write(json.dumps(event, separators=(",", ":")) + "\n")
        if sink_delay:
            time.sleep(sink_delay)
    sync_seconds = time.perf_counter() - sync_start

    queue_capacity = min(count, 1024)
    work_queue = queue.Queue(maxsize=max(1, queue_capacity))
    async_sink = io.StringIO()

    def writer():
        while True:
            item = work_queue.get()
            try:
                if item is None:
                    return
                async_sink.write(json.dumps(item, separators=(",", ":")) + "\n")
                if sink_delay:
                    time.sleep(sink_delay)
            finally:
                work_queue.task_done()

    worker = threading.Thread(target=writer, daemon=True)
    worker.start()
    producer_start = time.perf_counter()
    for _ in range(count):
        work_queue.put(event)
    producer_seconds = time.perf_counter() - producer_start
    work_queue.put(None)
    work_queue.join()
    worker.join()
    async_total_seconds = time.perf_counter() - producer_start

    return {
        "experiment": "logging_formatting_and_buffer_volume",
        "records_per_run": count,
        "repeats": repeats,
        "median_seconds": {name: statistics.median(times) for name, times in samples.items()},
        "median_nanoseconds_per_record": {name: statistics.median(times) * 1e9 / count for name, times in samples.items()},
        "bytes_per_record": sizes,
        "synchronous_sink_seconds_with_configured_delay": sync_seconds,
        "bounded_async_queue_capacity": queue_capacity,
        "bounded_async_producer_seconds": producer_seconds,
        "bounded_async_total_drain_seconds": async_total_seconds,
        "simulated_sink_delay_microseconds_per_record": sink_delay_us,
        "expected": "Structured serialization costs CPU and bytes; async buffering can reduce producer wait for a time but still incurs drain cost and bounded-queue backpressure.",
        "limitations": ["The sink is in memory with an artificial delay, not real disk/network/exporter I/O.", "Thread scheduling, producer backpressure, data allocations, and one fixed Python record make results environment-specific.", "Not a general logger or sync/async framework ranking."],
    }


def sampling_experiment(events, rare_events, rate, seed):
    rng = random.Random(seed)
    rare_indexes = set(range(max(0, events - rare_events), events))
    kept = {index for index in range(events) if rng.random() < rate}
    kept_rare = len(rare_indexes & kept)
    expected_any_rare = 1 - (1 - rate) ** rare_events
    return {
        "experiment": "uniform_sampling_and_rare_event_loss",
        "events": events,
        "rare_events": rare_events,
        "sampling_rate": rate,
        "seed": seed,
        "sampled_events": len(kept),
        "sampled_rare_events": kept_rare,
        "analytical_probability_of_preserving_at_least_one_rare_event": expected_any_rare,
        "expected": "Uniform sampling reduces volume but can miss rare errors; an error-aware policy changes retention and must be evaluated separately.",
        "limitations": ["Synthetic independent Bernoulli decisions; not a production sampler or confidence interval."],
    }


def exporter_outage_experiment(rate, outage, capacity):
    produced = int(rate * outage)
    buffered = min(produced, capacity)
    dropped = max(0, produced - capacity)
    time_to_fill = capacity / rate if rate else None
    return {
        "experiment": "bounded_telemetry_queue_during_exporter_outage",
        "events_per_second": rate,
        "outage_seconds": outage,
        "queue_capacity_events": capacity,
        "events_produced": produced,
        "events_buffered": buffered,
        "events_dropped": dropped,
        "time_to_fill_seconds_at_constant_rate": time_to_fill,
        "expected": "A bounded queue limits memory and makes loss visible; an unbounded queue transfers exporter failure into application memory pressure.",
        "limitations": ["Fluid average-rate model; burstiness, retry policy, persistence, and recovery throughput are omitted."],
    }


def cardinality_experiment(base_series):
    return {
        "experiment": "metric_cardinality_growth",
        "base_series": base_series,
        "scenarios": [
            {"dimension_values": values, "series_if_added_as_label": base_series * values}
            for values in (5, 100, 10000)
        ],
        "expected": "Adding a dimension multiplies series roughly by the number of values; multiple independent dimensions multiply each other.",
        "limitations": ["Assumes each value appears with every existing series; real combinations may be sparse."],
    }


def alert_experiment():
    values = [9, 11, 9, 11, 9, 11, 9, 11]
    naive_changes = sum((values[i] > 10) != (values[i - 1] > 10) for i in range(1, len(values)))
    evaluated = obs_kit.evaluate_alerts({
        "series": [{"timestamp": i, "value": value} for i, value in enumerate(values)],
        "policy": {"threshold": 10, "resolve_threshold": 8, "operator": "gt"},
    })
    slo = obs_kit.calculate_slo({"target": 0.999, "total_events": 10000, "bad_events": 30})
    return {
        "experiment": "alert_flapping_hysteresis_and_burn_rate",
        "values_around_threshold": values,
        "threshold_only_state_changes": naive_changes,
        "hysteretic_state_changes": evaluated["state_transitions"],
        "sample_error_ratio": slo["observed_bad_ratio"],
        "sample_burn_rate": slo["burn_rate"],
        "expected": "A resolve threshold/hysteresis reduces flapping; burn rate expresses consumption relative to a target, subject to comparable denominator and window.",
        "limitations": ["Synthetic equally weighted samples; no multi-window or notification-routing model."],
    }


def health_experiment(replicas, dependency_available):
    return {
        "experiment": "deep_health_check_dependency_cascade",
        "replicas": replicas,
        "dependency_available": dependency_available,
        "processes_live": replicas,
        "replicas_failing_dependency_dependent_liveness": replicas if not dependency_available else 0,
        "replicas_failing_dependency_aware_readiness": replicas if not dependency_available else 0,
        "expected": "A liveness check coupled to a shared dependency can restart every replica at once. Separate process liveness from dependency and readiness signals; readiness policy must reflect degradation behavior.",
        "limitations": ["Logical illustration only; actual orchestrator timing, traffic removal, fallback, and dependency semantics vary."],
    }


def retention_experiment(gb_per_day, compression):
    return {
        "experiment": "retention_and_compression",
        "raw_gb_per_day": gb_per_day,
        "compression_ratio": compression,
        "retention_scenarios": [
            {"days": days, "stored_gb_estimate": gb_per_day * days * compression}
            for days in (7, 30, 90)
        ],
        "expected": "Storage scales linearly with retention and stored/raw compression ratio under constant volume.",
        "limitations": ["No replication, indexes, chunks, query cache, data growth, or storage billing minimums."],
    }


def correlation_experiment():
    trace = obs_kit.analyze_traces({"spans": [
        {"trace_id": "t", "span_id": "api", "name": "request", "start": 1, "end": 5},
        {"trace_id": "t", "span_id": "worker", "parent_span_id": "missing-publisher", "name": "queued job", "start": 6, "end": 9},
    ]})
    return {
        "experiment": "correlation_across_async_boundary",
        "missing_parent_span_ids": trace["missing_parent_span_ids"],
        "expected": "A job without propagated context cannot be joined to its producer by parent-child trace relation; a stable job/correlation ID in safe metadata or a span link may close the gap.",
        "limitations": ["A synthetic trace graph; no queue or propagation protocol is exercised."],
    }


def silent_flow_experiment():
    return {
        "experiment": "business_failure_with_normal_infrastructure",
        "infrastructure": {"cpu_percent": 35, "memory_percent": 48, "process_up": True},
        "business_events": {"eligible": 1000, "failed": 25, "failure_ratio": 0.025},
        "expected": "Infrastructure can be normal while business outcomes fail. Instrument a meaningful terminal outcome and its denominator for critical flows.",
        "limitations": ["Illustrative fixed data; does not define which business results count as valid."],
    }


def incident_timeline_experiment():
    with tempfile.TemporaryDirectory(prefix="obs-kit-timeline-") as directory:
        app = Path(directory) / "application.jsonl"
        deploy = Path(directory) / "deployment.jsonl"
        app.write_text(
            '{"timestamp":"2026-01-01T10:01:00Z","event":"checkout.failed","request_id":"r1"}\n'
            '{"timestamp":"2026-01-01T10:03:00Z","event":"checkout.recovered","request_id":"r2"}\n',
            encoding="utf-8",
        )
        deploy.write_text('{"timestamp":"2026-01-01T10:00:00Z","event":"deployment.completed","version":"v2"}\n', encoding="utf-8")
        timeline = obs_kit.build_timeline([str(app), str(deploy)])
    return {
        "experiment": "incident_timeline_reconstruction",
        "ordered_events": [{"event": item["event"], "source": Path(item["source"]).name, "timestamp": item["timestamp_original"]} for item in timeline["events"]],
        "expected": "Merge helps compare deploy and failures while retaining source; temporal order alone does not prove the deploy caused the failure.",
        "limitations": ["Synthetic aligned clocks and three events; real sources may have skew, ingestion delay, and incomplete intervals."],
    }


RUNNERS = {
    "logging": logging_experiment,
    "sampling": sampling_experiment,
    "exporter-outage": exporter_outage_experiment,
    "cardinality": cardinality_experiment,
    "alerts": alert_experiment,
    "health-checks": health_experiment,
    "retention": retention_experiment,
    "correlation": correlation_experiment,
    "silent-flow": silent_flow_experiment,
    "incident-timeline": incident_timeline_experiment,
}


def main():
    parser = argparse.ArgumentParser(description="Run bounded, local observability experiments.")
    parser.add_argument("experiment", choices=["all", *RUNNERS])
    parser.add_argument("--count", type=int, default=20000, help="logging experiment records (max 1,000,000)")
    parser.add_argument("--repeats", type=int, default=3, help="logging experiment repetitions (max 20)")
    parser.add_argument("--sink-delay-us", type=float, default=10, help="artificial sink delay per record for logging simulation")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--events", type=int, default=10000)
    parser.add_argument("--rare-events", type=int, default=1)
    parser.add_argument("--sampling-rate", type=float, default=0.01)
    parser.add_argument("--rate", type=float, default=100)
    parser.add_argument("--outage-seconds", type=float, default=60)
    parser.add_argument("--queue-capacity", type=int, default=1000)
    parser.add_argument("--base-series", type=int, default=50)
    parser.add_argument("--replicas", type=int, default=4)
    parser.add_argument("--dependency-available", action="store_true")
    parser.add_argument("--gb-per-day", type=float, default=0.5)
    parser.add_argument("--compression-ratio", type=float, default=0.4)
    args = parser.parse_args()
    if not 1 <= args.count <= 1_000_000 or not 1 <= args.repeats <= 20:
        parser.error("count must be 1..1,000,000 and repeats 1..20")
    if not 0 <= args.sampling_rate <= 1 or not 0 <= args.rare_events <= args.events:
        parser.error("sampling rate must be 0..1 and rare events must not exceed events")
    if args.rate < 0 or args.outage_seconds < 0 or args.queue_capacity < 0 or args.replicas < 1:
        parser.error("rate/outage/capacity must be non-negative and replicas >= 1")
    if args.compression_ratio < 0 or args.compression_ratio > 1 or args.gb_per_day < 0:
        parser.error("compression ratio must be 0..1 and GB/day non-negative")
    if args.sink_delay_us < 0:
        parser.error("sink delay must be non-negative")

    result = []
    if args.experiment in {"all", "logging"}:
        result.append(logging_experiment(args.count, args.repeats, args.sink_delay_us))
    if args.experiment in {"all", "sampling"}:
        result.append(sampling_experiment(args.events, args.rare_events, args.sampling_rate, args.seed))
    if args.experiment in {"all", "exporter-outage"}:
        result.append(exporter_outage_experiment(args.rate, args.outage_seconds, args.queue_capacity))
    if args.experiment in {"all", "cardinality"}:
        result.append(cardinality_experiment(args.base_series))
    if args.experiment in {"all", "alerts"}:
        result.append(alert_experiment())
    if args.experiment in {"all", "health-checks"}:
        result.append(health_experiment(args.replicas, args.dependency_available))
    if args.experiment in {"all", "retention"}:
        result.append(retention_experiment(args.gb_per_day, args.compression_ratio))
    if args.experiment in {"all", "correlation"}:
        result.append(correlation_experiment())
    if args.experiment in {"all", "silent-flow"}:
        result.append(silent_flow_experiment())
    if args.experiment in {"all", "incident-timeline"}:
        result.append(incident_timeline_experiment())
    json.dump(result[0] if args.experiment != "all" else result, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
