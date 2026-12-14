#!/usr/bin/env python3
"""Bounded local scrypt timing experiment using synthetic data only."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import math
import secrets
import statistics
import time
from typing import Sequence


MAX_MEMORY_BYTES = 256 * 1024 * 1024
SYNTHETIC_PASSWORD = b"application-security-lab-only-not-a-user-credential"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=2**14, help="scrypt CPU/memory cost (power of two)")
    parser.add_argument("--r", type=int, default=8)
    parser.add_argument("--p", type=int, default=1)
    parser.add_argument("--samples", type=int, default=5)
    args = parser.parse_args(argv)
    estimated_memory = 128 * args.n * args.r
    if args.n < 2 or args.n & (args.n - 1) or args.r < 1 or args.p < 1 or not 1 <= args.samples <= 20 or estimated_memory > MAX_MEMORY_BYTES:
        print(json.dumps({"status": "INCOMPLETE", "error": "Parameters are outside this lab's bounded range; values were not executed."}, sort_keys=True))
        return 2
    timings_ms: list[float] = []
    try:
        for _ in range(args.samples):
            salt = secrets.token_bytes(16)
            started = time.perf_counter()
            derived = hashlib.scrypt(SYNTHETIC_PASSWORD, salt=salt, n=args.n, r=args.r, p=args.p, dklen=32, maxmem=MAX_MEMORY_BYTES)
            timings_ms.append((time.perf_counter() - started) * 1000)
            # Recompute and compare without emitting either derived value.
            check = hashlib.scrypt(SYNTHETIC_PASSWORD, salt=salt, n=args.n, r=args.r, p=args.p, dklen=32, maxmem=MAX_MEMORY_BYTES)
            if not hmac.compare_digest(derived, check):
                raise RuntimeError("local deterministic verification failed")
    except (ValueError, MemoryError, RuntimeError):
        print(json.dumps({"status": "INCOMPLETE", "error": "Local scrypt run failed; secret-derived bytes were omitted."}, sort_keys=True))
        return 2
    ordered = sorted(timings_ms)
    p95_index = min(len(ordered) - 1, math.ceil(0.95 * len(ordered)) - 1)
    print(json.dumps({
        "status": "PASS",
        "experiment": "bounded-local-scrypt-calibration",
        "parameters": {"algorithm": "scrypt", "n": args.n, "r": args.r, "p": args.p, "dklen_bytes": 32, "samples": args.samples},
        "estimated_working_memory_bytes": estimated_memory,
        "latency_ms": {"min": round(min(timings_ms), 3), "median": round(statistics.median(timings_ms), 3), "p95_sample": round(ordered[p95_index], 3)},
        "synthetic_input_only": True,
        "salt_emitted": False,
        "limitations": ["This microbenchmark is not a universal password-storage recommendation or an offline-cracking assessment.", "It measures one local runtime/host without realistic authentication concurrency, queueing, memory contention, attacker throughput, password distribution or production throttling.", "The fixed input is synthetic and no real password or derived value is emitted."],
    }, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
