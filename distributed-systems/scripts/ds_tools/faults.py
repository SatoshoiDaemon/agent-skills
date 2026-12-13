"""Seeded discrete-event network fault simulation."""

from __future__ import annotations

import heapq
import random
from typing import Any

from .common import integer, mapping, number, sequence, string


def simulate(data: dict[str, Any]) -> dict[str, Any]:
    seed = integer(data.get("seed", 0), "seed")
    rng = random.Random(seed)
    duration = number(data.get("duration", 100), "duration", minimum=0)
    base_delay = number(data.get("base_delay", 0), "base_delay", minimum=0)
    max_events = integer(data.get("max_events", 10000), "max_events", minimum=1, maximum=1000000)
    messages = sequence(data.get("messages", []), "messages")
    if len(messages) > 100000:
        raise ValueError("messages is limited to 100000 per run")
    partitions = sequence(data.get("partitions", []), "partitions")
    process_failures = sequence(data.get("process_failures", []), "process_failures")
    links = mapping(data.get("links", {}), "links")

    checked_process_failures: list[dict[str, Any]] = []
    for i, raw in enumerate(process_failures):
        failure = mapping(raw, f"process_failures[{i}]")
        node = string(failure.get("node"), f"process_failures[{i}].node")
        start = number(failure.get("start"), f"process_failures[{i}].start", minimum=0)
        mode = failure.get("mode", "crash-stop")
        if mode not in {"crash-stop", "crash-recovery"}:
            raise ValueError(f"process_failures[{i}].mode must be crash-stop or crash-recovery")
        end = None
        if mode == "crash-recovery":
            end = number(failure.get("end"), f"process_failures[{i}].end", minimum=start)
        recovery_mode = failure.get("recovery_mode", "drop")
        if recovery_mode not in {"drop", "defer"}:
            raise ValueError(f"process_failures[{i}].recovery_mode must be drop or defer")
        for prior in checked_process_failures:
            prior_end = prior["end"]
            new_end = end
            starts_before_prior_ends = prior_end is None or start < prior_end
            prior_starts_before_new_end = new_end is None or prior["start"] < new_end
            if prior["node"] == node and starts_before_prior_ends and prior_starts_before_new_end:
                raise ValueError(f"process_failures for {node} must not overlap")
        checked_process_failures.append({"node": node, "start": start, "end": end, "mode": mode, "recovery_mode": recovery_mode})

    checked_partitions: list[dict[str, Any]] = []
    for i, raw in enumerate(partitions):
        part = mapping(raw, f"partitions[{i}]")
        start = number(part.get("start"), f"partitions[{i}].start", minimum=0)
        end = number(part.get("end"), f"partitions[{i}].end", minimum=start)
        groups = sequence(part.get("groups", []), f"partitions[{i}].groups")
        normalized = []
        members: set[str] = set()
        for j, group in enumerate(groups):
            nodes = [string(node, f"partitions[{i}].groups[{j}] node") for node in sequence(group, f"partitions[{i}].groups[{j}]")]
            if len(set(nodes)) != len(nodes) or members.intersection(nodes):
                raise ValueError(f"partitions[{i}].groups must contain distinct nodes in disjoint groups")
            members.update(nodes)
            normalized.append(set(nodes))
        mode = part.get("mode", "drop")
        if mode not in {"drop", "defer"}:
            raise ValueError(f"partitions[{i}].mode must be drop or defer")
        checked_partitions.append({"start": start, "end": end, "groups": normalized, "mode": mode})

    checked_links: dict[str, dict[str, float]] = {}
    for route, raw in links.items():
        cfg = mapping(raw, f"links[{route!r}]")
        checked_links[route] = {
            "drop_probability": number(cfg.get("drop_probability", 0), f"links[{route}].drop_probability", minimum=0, maximum=1),
            "duplicate_probability": number(cfg.get("duplicate_probability", 0), f"links[{route}].duplicate_probability", minimum=0, maximum=1),
            "max_delay": number(cfg.get("max_delay", 0), f"links[{route}].max_delay", minimum=0),
            "reorder_probability": number(cfg.get("reorder_probability", 0), f"links[{route}].reorder_probability", minimum=0, maximum=1),
            "reorder_window": number(cfg.get("reorder_window", 0), f"links[{route}].reorder_window", minimum=0),
        }

    def partition_for(src: str, dst: str, at: float) -> dict[str, Any] | None:
        for part in checked_partitions:
            if part["start"] <= at < part["end"]:
                src_group = next((i for i, group in enumerate(part["groups"]) if src in group), None)
                dst_group = next((i for i, group in enumerate(part["groups"]) if dst in group), None)
                if src_group is not None and dst_group is not None and src_group != dst_group:
                    return part
        return None

    def process_failure_for(node: str, at: float) -> dict[str, Any] | None:
        for failure in checked_process_failures:
            if failure["node"] == node and at >= failure["start"] and (failure["end"] is None or at < failure["end"]):
                return failure
        return None

    events: list[tuple[float, int, dict[str, Any]]] = []
    deliveries: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []
    seq = 0

    def enqueue(message: dict[str, Any], at: float, copy_number: int = 0) -> None:
        nonlocal seq
        route = f"{message['src']}->{message['dst']}"
        source_failure = process_failure_for(message["src"], at)
        if source_failure:
            dropped.append({"id": message["id"], "copy": copy_number, "at": at, "reason": "source_process_down"})
            return
        fault = checked_links.get(route, {})
        if rng.random() < fault.get("drop_probability", 0):
            dropped.append({"id": message["id"], "copy": copy_number, "at": at, "reason": "link_drop"})
            return
        delay = base_delay + (rng.uniform(0, fault.get("max_delay", 0)) if fault else 0)
        if fault and rng.random() < fault["reorder_probability"]:
            delay += rng.uniform(0, fault["reorder_window"])
        deliver_at = at + delay
        part = partition_for(message["src"], message["dst"], at)
        if part:
            if part["mode"] == "drop":
                dropped.append({"id": message["id"], "copy": copy_number, "at": at, "reason": "partition"})
                return
            deliver_at = max(deliver_at, part["end"])
        seq += 1
        heapq.heappush(events, (deliver_at, seq, {**message, "copy": copy_number, "scheduled_at": at}))

    for i, raw in enumerate(messages):
        msg = mapping(raw, f"messages[{i}]")
        for field in ("id", "src", "dst"):
            string(msg.get(field), f"messages[{i}].{field}")
        at = number(msg.get("at", 0), f"messages[{i}].at", minimum=0)
        enqueue(msg, at)
        route = f"{msg['src']}->{msg['dst']}"
        if rng.random() < checked_links.get(route, {}).get("duplicate_probability", 0):
            enqueue(msg, at, 1)

    while events and len(deliveries) + len(dropped) < max_events:
        delivered_at, _, event = heapq.heappop(events)
        if delivered_at > duration:
            seq += 1
            heapq.heappush(events, (delivered_at, seq, event))
            break
        destination_failure = process_failure_for(event["dst"], delivered_at)
        if destination_failure:
            if destination_failure["recovery_mode"] == "defer" and destination_failure["end"] is not None:
                seq += 1
                heapq.heappush(events, (destination_failure["end"], seq, event))
            else:
                dropped.append({"id": event["id"], "copy": event["copy"], "at": delivered_at, "reason": "destination_process_down"})
            continue
        part = partition_for(event["src"], event["dst"], delivered_at)
        if part and part["mode"] == "drop":
            dropped.append({"id": event["id"], "copy": event["copy"], "at": delivered_at, "reason": "partition_in_flight"})
            continue
        if part and part["mode"] == "defer":
            seq += 1
            heapq.heappush(events, (part["end"], seq, event))
            continue
        deliveries.append({"id": event["id"], "copy": event["copy"], "src": event["src"], "dst": event["dst"], "payload": event.get("payload"), "sent_at": event.get("at", 0), "delivered_at": delivered_at})

    return {
        "seed": seed,
        "duration": duration,
        "deliveries": deliveries,
        "dropped": dropped,
        "process_failures": checked_process_failures,
        "pending": [{"id": item[2]["id"], "copy": item[2]["copy"], "deliver_at": item[0]} for item in sorted(events)],
        "truncated": bool(events and len(deliveries) + len(dropped) >= max_events),
        "limitations": ["A discrete-event teaching model, not a TCP/IP, consensus, or operating-system simulator.", "A partition blocks only links that cross the declared groups; routing, retransmission, protocol buffers, volatile/durable process state, and crash recovery logic are not modeled.", "Process failure entries drop sends from a down source; messages already in flight may still arrive, and down destinations either drop or defer according to the explicit recovery_mode."],
    }
