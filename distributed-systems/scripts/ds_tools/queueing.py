"""Discrete-event queue, visibility-timeout, retry, and backpressure model."""

from __future__ import annotations

import heapq
import random
from collections import deque
from typing import Any

from .common import integer, mapping, number, sequence, string


def simulate(data: dict[str, Any]) -> dict[str, Any]:
    rng = random.Random(integer(data.get("seed", 0), "seed"))
    seed = data.get("seed", 0)
    messages = sequence(data.get("messages"), "messages")
    if len(messages) > 10000:
        raise ValueError("messages is limited to 10000 per run")
    group_names = sequence(data.get("consumer_groups", ["default"]), "consumer_groups")
    groups = [string(group, "consumer_groups item") for group in group_names]
    if not groups or len(set(groups)) != len(groups):
        raise ValueError("consumer_groups must contain unique names")
    consumers = integer(data.get("consumers", 1), "consumers", minimum=1, maximum=10000)
    concurrency = integer(data.get("concurrency_per_consumer", 1), "concurrency_per_consumer", minimum=1, maximum=10000)
    workers_per_group = consumers * concurrency
    visibility = number(data.get("visibility_timeout", 30), "visibility_timeout", minimum=0, allow_zero=False)
    max_attempts = integer(data.get("max_attempts", 5), "max_attempts", minimum=1, maximum=10000)
    base_backoff = number(data.get("retry_base_delay", 0), "retry_base_delay", minimum=0)
    max_backoff = number(data.get("retry_max_delay", 60), "retry_max_delay", minimum=0)
    jitter = data.get("jitter", "none")
    if jitter not in {"none", "full", "equal"}:
        raise ValueError("jitter must be none, full, or equal")
    max_backlog = data.get("max_backlog")
    if max_backlog is not None:
        max_backlog = integer(max_backlog, "max_backlog", minimum=1)
    producer_mode = data.get("producer_mode", "reject")
    if producer_mode not in {"reject", "block"}:
        raise ValueError("producer_mode must be reject or block")
    poll_interval = number(data.get("producer_poll_interval", 1), "producer_poll_interval", minimum=0, allow_zero=False)
    deduplicate_effects = bool(data.get("deduplicate_effects", False))
    max_events = integer(data.get("max_events", 100000), "max_events", minimum=1, maximum=1000000)
    max_time = number(data.get("max_time", 100000), "max_time", minimum=0)

    tasks: dict[tuple[str, str], dict[str, Any]] = {}
    events: list[tuple[float, int, int, str, Any]] = []
    ready: deque[tuple[str, str]] = deque()
    busy_by_group = {group: 0 for group in groups}
    next_sequence = 0
    event_count = 0
    peak_backlog = 0
    accepted = rejected = blocked = deliveries = acked = dead_lettered = effects = duplicate_effects = 0
    timeline: list[dict[str, Any]] = []
    timeline_truncated = False
    horizon_reached = False
    seen_effects: set[tuple[str, str]] = set()

    def push(at: float, priority: int, kind: str, value: Any) -> None:
        nonlocal next_sequence
        next_sequence += 1
        heapq.heappush(events, (at, priority, next_sequence, kind, value))

    def log(at: float, event: str, task: dict[str, Any], **extra: Any) -> None:
        nonlocal timeline_truncated
        if len(timeline) < 50000:
            timeline.append({"at": at, "event": event, "message": task["id"], "group": task["group"], **extra})
        else:
            timeline_truncated = True

    for i, raw in enumerate(messages):
        msg = mapping(raw, f"messages[{i}]")
        msg_id = string(msg.get("id"), f"messages[{i}].id")
        at = number(msg.get("at", 0), f"messages[{i}].at", minimum=0)
        if any(key[0] == msg_id for key in tasks):
            raise ValueError(f"duplicate message id: {msg_id}")
        service_time = number(msg.get("service_time", 1), f"messages[{i}].service_time", minimum=0)
        failures = integer(msg.get("failures", 0), f"messages[{i}].failures", minimum=0)
        ack_failures = integer(msg.get("ack_failures", 0), f"messages[{i}].ack_failures", minimum=0)
        effect_key = string(msg.get("effect_key", msg_id), f"messages[{i}].effect_key")
        for group in groups:
            key = (msg_id, group)
            task = {"id": msg_id, "group": group, "at": at, "service_time": service_time, "failures": failures,
                    "ack_failures": ack_failures, "effect_key": effect_key, "attempts": 0, "status": "scheduled",
                    "active_attempts": set(), "visibility_pending": set(), "ack_failures_used": 0, "effect_count": 0}
            tasks[key] = task
            push(at, 2, "publish", key)

    def outstanding_count() -> int:
        return sum(task["status"] not in {"scheduled", "acked", "rejected", "dead_letter"} for task in tasks.values())

    def dispatch(at: float) -> None:
        nonlocal deliveries
        while ready:
            found_index = None
            for idx, task_key in enumerate(ready):
                if busy_by_group[tasks[task_key]["group"]] < workers_per_group:
                    found_index = idx
                    break
            if found_index is None:
                return
            ready.rotate(-found_index)
            task_key = ready.popleft()
            ready.rotate(found_index)
            task = tasks[task_key]
            if task["status"] in {"acked", "dead_letter", "rejected"}:
                continue
            task["attempts"] += 1
            attempt = task["attempts"]
            task["status"] = "in_flight"
            task["active_attempts"].add(attempt)
            task["visibility_pending"].add(attempt)
            busy_by_group[task["group"]] += 1
            deliveries += 1
            log(at, "delivered", task, attempt=attempt)
            push(at + task["service_time"], 0, "complete", (task_key, attempt))
            push(at + visibility, 1, "visibility", (task_key, attempt))

    while events and event_count < max_events:
        at, _, _, kind, payload = heapq.heappop(events)
        if at > max_time:
            horizon_reached = True
            push(at, 2, kind, payload)
            break
        event_count += 1
        if kind == "publish":
            task = tasks[payload]
            if max_backlog is not None and outstanding_count() >= max_backlog:
                if producer_mode == "reject":
                    task["status"] = "rejected"
                    rejected += 1
                    log(at, "publish_rejected_backpressure", task)
                else:
                    blocked += 1
                    push(at + poll_interval, 2, "publish", payload)
                continue
            task["status"] = "ready"
            accepted += 1
            ready.append(payload)
            peak_backlog = max(peak_backlog, outstanding_count())
            log(at, "published", task, backlog=outstanding_count())
        elif kind == "retry":
            task = tasks[payload]
            if task["status"] not in {"acked", "dead_letter", "rejected"}:
                task["status"] = "ready"
                ready.append(payload)
                log(at, "retry_ready", task)
        elif kind == "visibility":
            task_key, attempt = payload
            task = tasks[task_key]
            if task["status"] not in {"acked", "dead_letter", "rejected"} and attempt in task["visibility_pending"]:
                task["visibility_pending"].remove(attempt)
                log(at, "visibility_timeout", task, attempt=attempt)
                if attempt >= max_attempts:
                    task["status"] = "dead_letter"
                    dead_lettered += 1
                    log(at, "dead_lettered", task, reason="visibility_timeout_limit")
                elif task["status"] != "ready":
                    task["status"] = "ready"
                    ready.append(task_key)
        elif kind == "complete":
            task_key, attempt = payload
            task = tasks[task_key]
            if attempt in task["active_attempts"]:
                task["active_attempts"].remove(attempt)
                busy_by_group[task["group"]] -= 1
            if task["status"] in {"acked", "dead_letter", "rejected"}:
                log(at, "late_completion_ignored", task, attempt=attempt)
            elif attempt <= task["failures"]:
                task["visibility_pending"].discard(attempt)
                log(at, "processing_failed", task, attempt=attempt)
                if attempt >= max_attempts:
                    task["status"] = "dead_letter"
                    dead_lettered += 1
                    log(at, "dead_lettered", task, reason="attempt_limit")
                else:
                    delay = min(max_backoff, base_backoff * (2 ** max(0, attempt - 1)))
                    if jitter == "full":
                        delay = rng.uniform(0, delay)
                    elif jitter == "equal":
                        delay = rng.uniform(delay / 2, delay)
                    task["status"] = "waiting_retry"
                    push(at + delay, 2, "retry", task_key)
            else:
                task["effect_count"] += 1
                effect_identity = (task["group"], task["effect_key"])
                if deduplicate_effects and effect_identity in seen_effects:
                    duplicate_effects += 1
                    log(at, "duplicate_effect_suppressed", task, attempt=attempt)
                else:
                    seen_effects.add(effect_identity)
                    effects += 1
                    log(at, "effect_applied", task, attempt=attempt)
                if task["ack_failures_used"] < task["ack_failures"]:
                    task["ack_failures_used"] += 1
                    log(at, "ack_lost", task, attempt=attempt)
                    if attempt >= max_attempts and not task["active_attempts"]:
                        task["status"] = "dead_letter"
                        dead_lettered += 1
                        log(at, "dead_lettered", task, reason="ack_attempt_limit")
                else:
                    task["visibility_pending"].clear()
                    task["status"] = "acked"
                    acked += 1
                    log(at, "acked", task, attempt=attempt)
        dispatch(at)
        peak_backlog = max(peak_backlog, outstanding_count())

    unfinished = [task for task in tasks.values() if task["status"] not in {"acked", "dead_letter", "rejected"}]
    return {
        "seed": seed,
        "groups": groups,
        "workers_per_group": workers_per_group,
        "message_group_tasks": len(tasks),
        "accepted": accepted,
        "rejected": rejected,
        "blocked_publish_attempts": blocked,
        "deliveries": deliveries,
        "acked": acked,
        "dead_lettered": dead_lettered,
        "effects_applied": effects,
        "duplicate_effects_suppressed": duplicate_effects,
        "peak_backlog": peak_backlog,
        "unfinished": [{"id": task["id"], "group": task["group"], "status": task["status"], "attempts": task["attempts"]} for task in unfinished],
        "truncated": bool(unfinished and (event_count >= max_events or horizon_reached)),
        "events_processed": event_count,
        "timeline": timeline,
        "timeline_truncated": timeline_truncated,
        "limitations": ["Service times and fault counts are inputs, not sampled from production distributions.", "The model uses one shared FIFO-ready collection, no broker persistence, broker-specific ordering, prefetch, batching, priority, or atomic effect/ack transaction.", "A successful effect followed by a lost acknowledgement can run again; deduplicate_effects is an idealized local ledger, not proof of transactional idempotency."],
    }
