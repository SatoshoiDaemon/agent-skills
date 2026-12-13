#!/usr/bin/env python3
"""Run small local demonstrations of performance mechanisms (not universal benchmarks)."""

from __future__ import annotations

import argparse
import asyncio
import concurrent.futures
import gc
import hashlib
import http.client
import http.server
import json
import math
import random
import statistics
import sys
import threading
import time
import tracemalloc
import zlib
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from perfkit import compare_samples


EXPERIMENTS = {
    "locality": "row-wise versus column-wise traversal of a Python matrix",
    "aos-soa": "tuple records versus parallel columns when reading one field",
    "algorithm-crossover": "linear scan versus set membership across input sizes",
    "allocation": "short-lived allocation versus reusing a bounded list",
    "gc": "cyclic object churn with collection enabled and deferred",
    "event-loop": "blocking sleep versus cooperative async wait and event-loop lag",
    "lock-contention": "shared locked counter versus per-worker local counters",
    "batching": "per-item function calls versus chunked processing",
    "cache": "repeated deterministic hashing with and without memoization",
    "cache-stampede": "concurrent misses with and without single-flight protection",
    "bounded-concurrency": "simulated I/O at two fixed worker-pool sizes",
    "queue-saturation": "finite backlog under arrival rates below and above service rate",
    "tail-latency": "a seeded mixture with a slow minority and its percentiles",
    "coordinated-omission": "open-loop samples versus a closed-loop client's missing arrivals",
    "statistical-inconclusive": "small apparent regression inside run-to-run noise and practical threshold",
    "serialization": "JSON serialization and zlib size/CPU trade-off",
    "abstraction": "direct call versus one wrapper layer",
    "connection-pooling": "new local HTTP connection per request versus keep-alive reuse",
}


def timing(fn: Callable[[], object], repeats: int) -> dict:
    samples, last = [], None
    for _ in range(repeats):
        start = time.perf_counter()
        last = fn()
        samples.append(time.perf_counter() - start)
    return {"seconds": samples, "median_seconds": statistics.median(samples), "last_result": last}


def peak_bytes(fn: Callable[[], object]) -> int:
    tracemalloc.start()
    try:
        fn()
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def run_locality(scale: int, repeats: int) -> dict:
    side = max(20, min(400, int(math.sqrt(scale))))
    matrix = [[(row * 31 + col) % 101 for col in range(side)] for row in range(side)]
    row = timing(lambda: sum(sum(values) for values in matrix), repeats)
    col = timing(lambda: sum(matrix[r][c] for c in range(side) for r in range(side)), repeats)
    assert row["last_result"] == col["last_result"]
    return {"hypothesis": "Contiguous traversal can use cache lines more effectively than strided traversal.",
            "setup": {"matrix_side": side, "elements": side * side},
            "results": {"row_major": row, "column_major": col},
            "metrics": ["elapsed_seconds", "checksum"],
            "limitations": ["Python interpreter and list-of-list indirection dominate this toy; it is not a hardware cache microbenchmark."]}


def run_aos_soa(scale: int, repeats: int) -> dict:
    n = min(scale, 100000)
    records = [(i, (i * 13) % 97) for i in range(n)]
    ids, values = list(range(n)), [(i * 13) % 97 for i in range(n)]
    aos = timing(lambda: sum(row[1] for row in records), repeats)
    soa = timing(lambda: sum(values), repeats)
    assert aos["last_result"] == soa["last_result"]
    return {"hypothesis": "Reading one field may favor a separate compact column; reading full records can favor record layout.",
            "setup": {"records": n}, "results": {"array_of_structures": aos, "structure_of_arrays": soa},
            "metrics": ["elapsed_seconds", "checksum"],
            "limitations": ["Python objects are not a packed native struct; use a native typed-array experiment to infer SIMD or cache-line effects."]}


def run_algorithm_crossover(scale: int, repeats: int) -> dict:
    sizes = sorted(set([8, 32, 128, 512, min(scale, 100000)]))
    rows = []
    for n in sizes:
        data = list(range(n))
        lookup = set(data)
        queries = [((i * 67) % (n + 1)) for i in range(128)]
        scan = timing(lambda: sum(q in data for q in queries), repeats)
        hashed = timing(lambda: sum(q in lookup for q in queries), repeats)
        rows.append({"size": n, "queries": len(queries), "linear_scan": scan, "hash_set": hashed})
    return {"hypothesis": "A simple scan can win at small N, while a hash set tends to scale better for repeated membership checks.",
            "setup": {"sizes": sizes, "query_count": 128}, "results": rows,
            "metrics": ["elapsed_seconds", "hits"],
            "limitations": ["Integer hashing, list layout, and CPython version determine crossover; this does not model arbitrary keys or mutation."]}


def run_allocation(scale: int, repeats: int) -> dict:
    n = min(scale, 100000)
    def allocate():
        rows = [(i, i + 1) for i in range(n)]
        return sum(a + b for a, b in rows)
    def reuse():
        rows = [None] * n
        for i in range(n):
            rows[i] = (i, i + 1)
        return sum(a + b for a, b in rows)
    allocated = timing(allocate, repeats)
    reused = timing(reuse, repeats)
    return {"hypothesis": "Avoiding repeated container allocation may reduce allocator work, but retaining/reusing memory has costs.",
            "setup": {"items": n}, "results": {"fresh_container": allocated, "preallocated_container": reused,
                                                    "peak_traced_bytes": {"fresh": peak_bytes(allocate), "preallocated": peak_bytes(reuse)}},
            "metrics": ["elapsed_seconds", "peak_traced_bytes", "checksum"],
            "limitations": ["The reused case still allocates tuple elements and both cases include Python loop/GC effects."]}


def run_gc(scale: int, repeats: int) -> dict:
    n = min(scale, 50000)
    class Cycle:
        def __init__(self):
            self.ref = self
    def churn():
        items = [Cycle() for _ in range(n)]
        del items
    def with_gc():
        gc.enable()
        churn()
        gc.collect()
    def deferred_gc():
        gc.disable()
        churn()
        collected = gc.collect()
        gc.enable()
        return collected
    enabled = timing(with_gc, repeats)
    deferred = timing(deferred_gc, repeats)
    gc.enable()
    return {"hypothesis": "Cyclic garbage collection can add pauses; deferring it can shift rather than eliminate collection cost.",
            "setup": {"self_referential_objects_per_run": n},
            "results": {"automatic_collection_enabled": enabled, "collection_deferred_then_forced": deferred},
            "metrics": ["elapsed_seconds", "collected_objects"],
            "limitations": ["This synthetic cyclic-object churn is not representative of most application heaps; always re-enable GC after the experiment."]}


async def _event_loop_case(blocking: bool) -> dict:
    loop = asyncio.get_running_loop()
    lags = []
    async def ticker():
        start = loop.time()
        expected = start
        while loop.time() - start < 0.12:
            expected += 0.005
            await asyncio.sleep(max(0, expected - loop.time()))
            lags.append(max(0, loop.time() - expected))
    async def work():
        await asyncio.sleep(0.02)
        if blocking:
            time.sleep(0.05)
        else:
            await asyncio.sleep(0.05)
    start = time.perf_counter()
    await asyncio.gather(ticker(), work())
    return {"elapsed_seconds": time.perf_counter() - start,
            "max_event_loop_lag_seconds": max(lags, default=0),
            "p99_event_loop_lag_seconds": sorted(lags)[min(len(lags) - 1, int(len(lags) * 0.99))] if lags else 0,
            "ticks": len(lags)}


def run_event_loop(scale: int, repeats: int) -> dict:
    blocking = [asyncio.run(_event_loop_case(True)) for _ in range(repeats)]
    cooperative = [asyncio.run(_event_loop_case(False)) for _ in range(repeats)]
    return {"hypothesis": "A synchronous wait on the event-loop thread delays unrelated scheduled callbacks; a cooperative wait yields.",
            "setup": {"blocking_or_async_wait_seconds": 0.05},
            "results": {"blocking": blocking, "cooperative": cooperative},
            "metrics": ["max_event_loop_lag_seconds", "p99_event_loop_lag_seconds", "ticks"],
            "limitations": ["Scheduler jitter and the host load affect these short timings; the synthetic wait is not CPU work."]}


def run_lock_contention(scale: int, repeats: int) -> dict:
    n, workers = min(scale, 200000), 4
    def locked():
        lock = threading.Lock()
        count = [0]
        def task(amount):
            for _ in range(amount):
                with lock:
                    count[0] += 1
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            list(pool.map(task, [n // workers] * workers))
        return count[0]
    def local():
        def task(amount):
            value = 0
            for _ in range(amount):
                value += 1
            return value
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            return sum(pool.map(task, [n // workers] * workers))
    return {"hypothesis": "Shared synchronization serializes increments; local aggregation avoids lock acquisition in the loop.",
            "setup": {"increments_per_run": (n // workers) * workers, "threads": workers},
            "results": {"shared_lock": timing(locked, repeats), "local_then_reduce": timing(local, repeats)},
            "metrics": ["elapsed_seconds", "increments"],
            "limitations": ["CPython's GIL and thread scheduling confound CPU parallelism; use native code/counters to study cache coherence or false sharing."]}


def run_batching(scale: int, repeats: int) -> dict:
    n = min(scale, 100000)
    values = list(range(n))
    def transform(value):
        return (value * 3 + 1) % 97
    def per_item():
        result = 0
        for value in values:
            result += transform(value)
        return result
    def chunks():
        result = 0
        for start in range(0, n, 64):
            chunk = values[start:start + 64]
            result += sum((value * 3 + 1) % 97 for value in chunk)
        return result
    return {"hypothesis": "Batching can amortize fixed per-call work; it may increase per-item waiting in real systems.",
            "setup": {"items": n, "batch_size": 64},
            "results": {"per_item_call": timing(per_item, repeats), "batched_loop": timing(chunks, repeats)},
            "metrics": ["elapsed_seconds", "checksum"],
            "limitations": ["This isolates Python function/loop overhead, not network/database batch latency or payload limits."]}


def run_cache(scale: int, repeats: int) -> dict:
    n = min(scale, 100000)
    keys = [f"key-{i % 64}".encode() for i in range(n)]
    def compute(key):
        digest = key
        for _ in range(20):
            digest = hashlib.sha256(digest).digest()
        return digest
    def uncached():
        return sum(compute(key)[0] for key in keys)
    def cached():
        cache = {}
        for key in keys:
            if key not in cache:
                cache[key] = compute(key)
        return sum(cache[key][0] for key in keys)
    return {"hypothesis": "Repeated deterministic work over a small key set can benefit from memoization.",
            "setup": {"lookups": n, "distinct_keys": min(n, 64)},
            "results": {"uncached": timing(uncached, repeats), "memoized": timing(cached, repeats)},
            "metrics": ["elapsed_seconds", "checksum"],
            "limitations": ["The cache is in-process and unbounded only within this fixed test; production needs cardinality, invalidation, and memory limits."]}


def run_cache_stampede(scale: int, repeats: int) -> dict:
    workers = min(16, max(2, min(scale, 16)))
    def trial(single_flight: bool):
        cache = {}
        calls = [0]
        lock = threading.Lock()
        barrier = threading.Barrier(workers)
        def worker(_):
            barrier.wait()
            if "key" in cache:
                return cache["key"]
            if single_flight:
                with lock:
                    if "key" in cache:
                        return cache["key"]
                    calls[0] += 1
                    time.sleep(0.003)
                    cache["key"] = "value"
                    return cache["key"]
            with lock:
                calls[0] += 1
            time.sleep(0.003)
            cache["key"] = "value"
            return "value"
        start = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            list(pool.map(worker, range(workers)))
        return {"elapsed_seconds": time.perf_counter() - start, "duplicate_computations": calls[0]}
    return {"hypothesis": "Simultaneous cache misses can duplicate expensive work; per-key single-flight can coalesce it.",
            "setup": {"concurrent_callers": workers, "same_cache_key": True},
            "results": {"uncoordinated_miss": [trial(False) for _ in range(repeats)],
                        "single_flight": [trial(True) for _ in range(repeats)]},
            "metrics": ["duplicate_computations", "elapsed_seconds"],
            "limitations": ["A process-local lock does not coordinate multiple hosts; failure, timeout, and key-cardinality behavior need separate design."]}


def run_bounded_concurrency(scale: int, repeats: int) -> dict:
    tasks = min(max(scale, 16), 512)
    def trial(workers):
        def work(_):
            time.sleep(0.002)
            return 1
        start = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            completed = sum(pool.map(work, range(tasks)))
        return {"elapsed_seconds": time.perf_counter() - start, "completed": completed, "workers": workers}
    return {"hypothesis": "More workers may overlap simulated I/O but are bounded; the best point depends on overhead and resource limits.",
            "setup": {"tasks": tasks, "worker_counts": [4, 16]},
            "results": {str(workers): [trial(workers) for _ in range(repeats)] for workers in (4, 16)},
            "metrics": ["elapsed_seconds", "completed"],
            "limitations": ["Sleep simulates wait only; it says nothing about CPU-bound parallelism, sockets, or a downstream service."]}


def run_queue_saturation(scale: int, repeats: int) -> dict:
    ticks, capacity = min(max(scale, 50), 1000), 32
    def simulate(arrivals, service, cap):
        queue = 0
        peak = rejected = 0
        history = []
        for _ in range(ticks):
            queue = max(0, queue - service)
            accepted = min(arrivals, cap - queue)
            rejected += arrivals - accepted
            queue += accepted
            peak = max(peak, queue)
            history.append(queue)
        return {"peak_queue": peak, "final_queue": queue, "rejected": rejected,
                "queue_samples": history[:20], "steady_rates_per_tick": {"arrival": arrivals, "service": service}}
    return {"hypothesis": "When offered arrivals exceed service, backlog grows until bounded capacity rejects work.",
            "setup": {"ticks": ticks, "queue_capacity": capacity},
            "results": {"below_service_rate": simulate(1, 2, capacity),
                        "above_service_rate": simulate(3, 2, capacity)},
            "metrics": ["peak_queue", "final_queue", "rejected"],
            "limitations": ["Discrete deterministic arrivals hide variance, priorities, retries, and service-time distributions."]}


def run_tail_latency(scale: int, repeats: int) -> dict:
    count = min(max(scale, 1000), 100000)
    rng = random.Random(42)
    values = [0.002 if rng.random() < 0.99 else 0.050 for _ in range(count)]
    values.sort()
    def q(p):
        return values[min(count - 1, math.ceil(p * count) - 1)]
    return {"hypothesis": "A small slow subpopulation can have little effect on the mean while dominating high percentiles.",
            "setup": {"samples": count, "seed": 42, "mixture": "99% 2ms, 1% 50ms"},
            "results": {"p50_seconds": q(0.50), "p95_seconds": q(0.95), "p99_seconds": q(0.99),
                        "p99_9_seconds": q(0.999), "mean_seconds": statistics.fmean(values)},
            "metrics": ["mean", "p50", "p95", "p99", "p99.9"],
            "limitations": ["The mixture is synthetic and the quantiles depend on sample size and chosen probabilities."]}


def run_coordinated_omission(scale: int, repeats: int) -> dict:
    base = 0.01
    stall_start, stall_end = 2.0, 3.0
    open_arrivals = [i * 0.05 for i in range(min(max(scale, 100), 1000))]
    open_latencies = [max(base, stall_end - arrival + base) if stall_start <= arrival < stall_end else base
                      for arrival in open_arrivals]
    closed_latencies, now, deadline = [], 0.0, 5.0
    while now < deadline and len(closed_latencies) < 1000:
        latency = max(base, stall_end - now + base) if stall_start <= now < stall_end else base
        closed_latencies.append(latency)
        now += latency + 0.05
    def quantile(values, p):
        ordered = sorted(values)
        return ordered[min(len(ordered)-1, math.ceil(p * len(ordered)) - 1)]
    return {"hypothesis": "A client that waits for each response stops sampling during stalls, understating how many arrivals would have been delayed.",
            "setup": {"open_loop_interval_seconds": 0.05, "think_time_seconds": 0.05,
                      "stall_window_seconds": [stall_start, stall_end], "base_service_seconds": base},
            "results": {"open_loop": {"requests": len(open_latencies), "p99_seconds": quantile(open_latencies, 0.99),
                                       "latencies_during_stall": sum(x > base for x in open_latencies)},
                        "closed_loop": {"requests": len(closed_latencies), "p99_seconds": quantile(closed_latencies, 0.99),
                                        "latencies_during_stall": sum(x > base for x in closed_latencies)}},
            "metrics": ["request_count", "p99_seconds", "slow_samples"],
            "limitations": ["This deterministic model illustrates missing arrivals; use a validated histogram recorder for real coordinated-omission handling."]}


def run_statistical_inconclusive(scale: int, repeats: int) -> dict:
    count = min(max(scale, 30), 300)
    rng = random.Random(73)
    baseline = [rng.gauss(0.020, 0.001) for _ in range(count)]
    candidate = [rng.gauss(0.02005, 0.001) for _ in range(count)]
    comparison = compare_samples(baseline, candidate, min_change_pct=3,
                                 iterations=500, seed=91)
    return {"hypothesis": "A tiny observed regression within noise and below a practical threshold should remain inconclusive.",
            "setup": {"samples_per_variant": count, "seed": 73,
                      "candidate_shift_seconds": 0.00005, "practical_threshold_percent": 3},
            "results": {"comparison": comparison},
            "metrics": ["median_change_percent", "bootstrap_interval", "verdict"],
            "limitations": ["Synthetic independent normal samples illustrate a decision rule, not a benchmark design or universal significance threshold."]}


def run_serialization(scale: int, repeats: int) -> dict:
    n = min(scale, 10000)
    data = [{"id": i, "name": f"item-{i % 50}", "values": [i, i + 1, i + 2]} for i in range(n)]
    def encode():
        return json.dumps(data, separators=(",", ":")).encode()
    raw = encode()
    compressed = zlib.compress(raw, level=6)
    enc = timing(encode, repeats)
    comp = timing(lambda: zlib.compress(raw, level=6), repeats)
    return {"hypothesis": "Compression can reduce transfer size while consuming CPU; serialization and compression are separate costs.",
            "setup": {"items": n, "compression": "zlib level 6"},
            "results": {"json_encode": enc, "compress_existing_json": comp,
                        "uncompressed_bytes": len(raw), "compressed_bytes": len(compressed),
                        "compression_ratio": len(compressed) / len(raw) if raw else None},
            "metrics": ["elapsed_seconds", "payload_bytes", "compression_ratio"],
            "limitations": ["No network transfer is measured; real content, transport, hardware, and compression settings alter the trade-off."]}


def run_abstraction(scale: int, repeats: int) -> dict:
    n = min(scale, 100000)
    def direct(x):
        return x * 3 + 1
    def wrapper(x):
        return direct(x)
    direct_result = timing(lambda: sum(direct(i) for i in range(n)), repeats)
    wrapped_result = timing(lambda: sum(wrapper(i) for i in range(n)), repeats)
    return {"hypothesis": "A wrapper can add dispatch overhead in a hot per-item path, though optimized runtimes may inline it.",
            "setup": {"calls": n}, "results": {"direct": direct_result, "one_wrapper": wrapped_result},
            "metrics": ["elapsed_seconds", "checksum"],
            "limitations": ["CPython cannot be used to infer JIT/native inlining; source readability and call frequency matter more than this toy ratio."]}


class _QuietHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def do_GET(self):
        body = b"ok"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass


def run_connection_pooling(scale: int, repeats: int) -> dict:
    requests = min(max(scale, 2), 100)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_port
    def fresh_connections():
        for _ in range(requests):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
            conn.request("GET", "/")
            response = conn.getresponse()
            response.read()
            conn.close()
    def reused_connection():
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
        try:
            for _ in range(requests):
                conn.request("GET", "/")
                response = conn.getresponse()
                response.read()
        finally:
            conn.close()
    try:
        fresh = timing(fresh_connections, repeats)
        reused = timing(reused_connection, repeats)
    finally:
        server.shutdown()
        server.server_close()
    return {"hypothesis": "Reusing a TCP connection avoids repeated local connection setup; WAN/TLS costs are not represented.",
            "setup": {"requests_per_trial": requests, "target": "local loopback HTTP/1.1 server"},
            "results": {"fresh_connection_each_request": fresh, "connection_reuse": reused},
            "metrics": ["elapsed_seconds"],
            "limitations": ["Loopback excludes DNS, TLS, WAN, proxies, and production server limits; no universal ratio should be inferred."]}


RUNNERS = {
    "locality": run_locality, "aos-soa": run_aos_soa, "algorithm-crossover": run_algorithm_crossover,
    "allocation": run_allocation, "gc": run_gc, "event-loop": run_event_loop,
    "lock-contention": run_lock_contention, "batching": run_batching, "cache": run_cache,
    "cache-stampede": run_cache_stampede, "bounded-concurrency": run_bounded_concurrency,
    "queue-saturation": run_queue_saturation, "tail-latency": run_tail_latency,
    "coordinated-omission": run_coordinated_omission, "statistical-inconclusive": run_statistical_inconclusive,
    "serialization": run_serialization,
    "abstraction": run_abstraction, "connection-pooling": run_connection_pooling,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=sorted(RUNNERS))
    parser.add_argument("--scale", type=int, default=5000, help="bounded dataset/task size (default: 5000)")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if not (1 <= args.scale <= 100000) or not (1 <= args.repeats <= 10):
        parser.error("scale must be 1..100000 and repeats 1..10")
    report = RUNNERS[args.experiment](args.scale, args.repeats)
    report.update({"experiment": args.experiment, "environment": {"python": __import__("platform").python_version(),
                                                                    "platform": __import__("platform").platform()},
                   "reproduction": f"python experiments/performance_lab.py {args.experiment} --scale {args.scale} --repeats {args.repeats}"})
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
