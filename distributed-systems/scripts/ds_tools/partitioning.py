"""Compare key placement, skew, hot keys, and estimated movement."""

from __future__ import annotations

import hashlib
import math
from bisect import bisect_left
from typing import Any

from .common import integer, mapping, number, sequence, string


def _digest(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest(), "big")


def _assign(keys: list[tuple[str, float]], count: int, strategy: str) -> dict[str, str]:
    shards = [f"s{i:04d}" for i in range(count)]
    result: dict[str, str] = {}
    if strategy == "hash":
        return {key: shards[_digest(key) % count] for key, _ in keys}
    if strategy == "range":
        total = sum(weight for _, weight in keys)
        cumulative = 0.0
        for key, weight in sorted(keys):
            index = min(count - 1, int(cumulative / total * count)) if total else 0
            result[key] = shards[index]
            cumulative += weight
        return result
    if strategy == "consistent":
        ring: list[tuple[int, str]] = []
        for shard in shards:
            for vnode in range(64):
                ring.append((_digest(f"{shard}:{vnode}"), shard))
        ring.sort()
        positions = [position for position, _ in ring]
        for key, _ in keys:
            point = _digest(key)
            index = bisect_left(positions, point)
            result[key] = ring[index % len(ring)][1]
        return result
    if strategy == "rendezvous":
        for key, _ in keys:
            result[key] = max(shards, key=lambda shard: _digest(f"{key}\\0{shard}"))
        return result
    raise ValueError("strategy must be hash, range, consistent, or rendezvous")


def analyze(data: dict[str, Any]) -> dict[str, Any]:
    raw_keys = sequence(data.get("keys"), "keys")
    if not raw_keys:
        raise ValueError("keys must not be empty")
    if len(raw_keys) > 100000:
        raise ValueError("keys is limited to 100000 entries")
    keys: list[tuple[str, float]] = []
    seen: set[str] = set()
    for i, raw in enumerate(raw_keys):
        if isinstance(raw, str):
            key, weight = raw, 1.0
        else:
            item = mapping(raw, f"keys[{i}]")
            key = string(item.get("key"), f"keys[{i}].key")
            weight = number(item.get("weight", 1), f"keys[{i}].weight", minimum=0)
        if key in seen:
            raise ValueError(f"duplicate key: {key}")
        seen.add(key)
        keys.append((key, weight))
    if sum(weight for _, weight in keys) <= 0:
        raise ValueError("total key weight must be greater than zero")
    old_count = integer(data.get("old_shards", data.get("shards", 4)), "old_shards", minimum=1, maximum=1000)
    new_count = integer(data.get("new_shards", data.get("shards", 4)), "new_shards", minimum=1, maximum=1000)
    strategies = sequence(data.get("strategies", ["hash", "range", "consistent", "rendezvous"]), "strategies")
    reports: list[dict[str, Any]] = []
    for raw_strategy in strategies:
        strategy = string(raw_strategy, "strategies item")
        if strategy == "rendezvous" and len(keys) * max(old_count, new_count) > 2000000:
            raise ValueError("rendezvous analysis is limited to 2000000 key-shard comparisons")
        old = _assign(keys, old_count, strategy)
        current = _assign(keys, new_count, strategy)
        loads = {f"s{i:04d}": 0.0 for i in range(new_count)}
        moved_weight = 0.0
        for key, weight in keys:
            loads[current[key]] += weight
            if old[key] != current[key]:
                moved_weight += weight
        ordered = sorted(keys, key=lambda pair: pair[1], reverse=True)
        loads_only = list(loads.values())
        mean = sum(loads_only) / len(loads_only)
        variance = sum((load - mean) ** 2 for load in loads_only) / len(loads_only)
        reports.append({
            "strategy": strategy,
            "shards": new_count,
            "loads": loads,
            "max_to_mean_load": max(loads_only) / mean if mean else None,
            "coefficient_of_variation": math.sqrt(variance) / mean if mean else None,
            "hot_keys": [{"key": key, "weight": weight, "shard": current[key]} for key, weight in ordered[:5]],
            "moved_key_count": sum(old[key] != current[key] for key, _ in keys),
            "moved_weight": moved_weight,
            "moved_weight_fraction": moved_weight / sum(weight for _, weight in keys),
        })
    return {
        "keys": len(keys),
        "old_shards": old_count,
        "new_shards": new_count,
        "reports": reports,
        "limitations": ["Key weights approximate load or bytes and assume a stationary workload.", "Range placement uses weighted key-order cuts; it does not model database indexes, split-point selection, replication, migration throttling, or range-boundary metadata.", "Consistent hashing uses a fixed 64 virtual nodes per shard; movement and balance depend on the chosen key sample and ring parameters.", "Movement counts are estimates for a uniform keyspace; actual migration costs depend on partition size, locality, write rate, and transfer overhead."],
    }
