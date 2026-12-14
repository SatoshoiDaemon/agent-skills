"""Seeded retry amplification and backoff schedule analysis."""

from __future__ import annotations

import heapq
import random
from collections import Counter
from typing import Any

from .common import integer, number


def analyze(data: dict[str, Any]) -> dict[str, Any]:
    seed = integer(data.get("seed", 0), "seed")
    rng = random.Random(seed)
    requests = integer(data.get("requests", 100), "requests", minimum=1, maximum=100000)
    initial_rate = number(data.get("initial_rate_per_second", requests), "initial_rate_per_second", minimum=0, allow_zero=False)
    outage = number(data.get("outage_duration", 10), "outage_duration", minimum=0)
    max_attempts = integer(data.get("max_attempts", 5), "max_attempts", minimum=1, maximum=100)
    base = number(data.get("base_delay", 0.1), "base_delay", minimum=0)
    cap = number(data.get("max_delay", 10), "max_delay", minimum=0)
    bucket = number(data.get("bucket_seconds", 1), "bucket_seconds", minimum=0, allow_zero=False)
    jitter = data.get("jitter", "full")
    if jitter not in {"none", "full", "equal", "decorrelated"}:
        raise ValueError("jitter must be none, full, equal, or decorrelated")
    if requests * max_attempts > 1000000:
        raise ValueError("requests multiplied by max_attempts is limited to 1000000")
    budget_fraction = data.get("retry_budget_fraction")
    if budget_fraction is not None:
        budget_fraction = number(budget_fraction, "retry_budget_fraction", minimum=0, maximum=100)
        retry_budget = int(requests * budget_fraction)
    else:
        retry_budget = None
    initial_times = [i / initial_rate for i in range(requests)]
    events: list[tuple[float, int, int]] = []
    for i, at in enumerate(initial_times):
        heapq.heappush(events, (at, 1, i))
    attempts_by_bucket: Counter[int] = Counter()
    retries = suppressed = failed_during_outage = succeeded_after_recovery = 0
    previous_delay = [base] * requests
    budget_used = 0
    event_limit = requests * max_attempts + 1
    events_processed = 0

    while events and events_processed < event_limit:
        at, attempt, request_index = heapq.heappop(events)
        events_processed += 1
        if attempt > 1:
            retries += 1
        attempts_by_bucket[int(at // bucket)] += 1
        if at >= outage:
            succeeded_after_recovery += 1
            continue
        failed_during_outage += 1
        if attempt >= max_attempts:
            continue
        if retry_budget is not None and budget_used >= retry_budget:
            suppressed += 1
            continue
        ceiling = min(cap, base * (2 ** (attempt - 1)))
        if jitter == "none":
            delay = ceiling
        elif jitter == "full":
            delay = rng.uniform(0, ceiling)
        elif jitter == "equal":
            delay = rng.uniform(ceiling / 2, ceiling)
        else:
            delay = rng.uniform(base, max(base, previous_delay[request_index] * 3))
            delay = min(cap, delay)
        previous_delay[request_index] = delay
        budget_used += 1
        heapq.heappush(events, (at + delay, attempt + 1, request_index))

    buckets = [{"start": index * bucket, "end": (index + 1) * bucket, "attempts": count, "attempts_per_second": count / bucket}
               for index, count in sorted(attempts_by_bucket.items())]
    return {
        "seed": seed,
        "initial_requests": requests,
        "total_attempts": sum(attempts_by_bucket.values()),
        "retry_attempts": retries,
        "retry_amplification": sum(attempts_by_bucket.values()) / requests,
        "failed_attempts_during_outage": failed_during_outage,
        "requests_succeeded_after_recovery": succeeded_after_recovery,
        "suppressed_retries_by_budget": suppressed,
        "retry_budget": {"limit": retry_budget, "used": budget_used} if retry_budget is not None else None,
        "max_bucket_attempts_per_second": max((entry["attempts_per_second"] for entry in buckets), default=0),
        "buckets": buckets,
        "limitations": ["All initial requests are spaced at a constant configured rate and share one outage-recovery instant.", "This model does not include server queueing, timeout censoring, circuit breakers, multi-layer retry multiplication, token refill windows, or success probabilities during a partial outage.", "The output is a policy comparison aid, not a capacity or availability guarantee."],
    }
