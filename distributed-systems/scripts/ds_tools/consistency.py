"""Bounded history checker for sequential consistency and linearizability."""

from __future__ import annotations

from typing import Any

from .common import integer, json_key, mapping, number, sequence, string


def check(data: dict[str, Any]) -> dict[str, Any]:
    model = data.get("model", "linearizability")
    if model not in {"linearizability", "sequential"}:
        raise ValueError("model must be linearizability or sequential")
    raw_history = sequence(data.get("history"), "history")
    limit = integer(data.get("max_operations", 22), "max_operations", minimum=1, maximum=24)
    search_limit = integer(data.get("max_search_states", 250000), "max_search_states", minimum=1, maximum=1000000)
    if len(raw_history) > limit:
        raise ValueError(f"history has {len(raw_history)} operations; limit is {limit}")
    initial = dict(mapping(data.get("initial_state", {}), "initial_state"))
    operations: list[dict[str, Any]] = []
    ids: set[str] = set()
    for i, raw in enumerate(raw_history):
        item = mapping(raw, f"history[{i}]")
        op_id = string(item.get("id", f"op-{i}"), f"history[{i}].id")
        if op_id in ids:
            raise ValueError(f"duplicate operation id: {op_id}")
        ids.add(op_id)
        client = string(item.get("client", "client-0"), f"history[{i}].client")
        start = number(item.get("start"), f"history[{i}].start")
        end = number(item.get("end"), f"history[{i}].end")
        if end < start:
            raise ValueError(f"history[{i}].end must be greater than or equal to start")
        op_type = item.get("type")
        if op_type not in {"read", "write"}:
            raise ValueError(f"history[{i}].type must be read or write")
        key = string(item.get("key", "register"), f"history[{i}].key")
        if op_type == "read" and "result" not in item:
            raise ValueError(f"history[{i}].result is required for read")
        if op_type == "write" and "value" not in item:
            raise ValueError(f"history[{i}].value is required for write")
        operations.append({**item, "id": op_id, "client": client, "start": start, "end": end, "type": op_type, "key": key})

    n = len(operations)
    predecessors = [0] * n
    for i, left in enumerate(operations):
        for j, right in enumerate(operations):
            if i == j:
                continue
            if model == "linearizability" and left["end"] <= right["start"]:
                predecessors[j] |= 1 << i
            if left["client"] == right["client"] and (left["start"], left["end"], i) < (right["start"], right["end"], j):
                predecessors[j] |= 1 << i

    all_done = (1 << n) - 1
    failed_states: set[tuple[int, str]] = set()
    explored = 0

    class SearchLimitExceeded(Exception):
        pass

    def search(done: int, state: dict[str, Any], path: list[str]) -> list[str] | None:
        nonlocal explored
        state_key = (done, json_key(state))
        if state_key in failed_states:
            return None
        explored += 1
        if explored > search_limit:
            raise SearchLimitExceeded
        if done == all_done:
            return path
        for i, op in enumerate(operations):
            bit = 1 << i
            if done & bit or predecessors[i] & ~done:
                continue
            next_state = dict(state)
            if op["type"] == "write":
                next_state[op["key"]] = op["value"]
            elif op["key"] not in next_state:
                observed = op["result"]
                if observed is not None:
                    continue
            elif next_state[op["key"]] != op["result"]:
                continue
            result = search(done | bit, next_state, path + [op["id"]])
            if result is not None:
                return result
        failed_states.add(state_key)
        return None

    incomplete = False
    try:
        witness = search(0, initial, [])
    except SearchLimitExceeded:
        witness = None
        incomplete = True
    return {
        "model": model,
        "status": "valid" if witness is not None else ("incomplete" if incomplete else "invalid"),
        "valid": witness is not None if not incomplete else None,
        "witness_order": witness,
        "operations": n,
        "search_states": explored,
        "max_search_states": search_limit,
        "supported_object": "A map of independent single-value registers with atomic read and write operations.",
        "limitations": ["Sequential consistency preserves each client's operation order but ignores real-time order between clients; linearizability also preserves non-overlapping real-time precedence.", "This checker accepts completed successful operations only. It does not model pending, failed, timed-out, compare-and-set, transactions, causal dependencies, or eventual convergence.", "Timestamps must reflect a trustworthy common observer or bounded clock model. Unsynchronized host wall clocks can create false conclusions.", "The exponential search is bounded by max_operations and max_search_states. An exhausted search is reported as incomplete rather than invalid; this is not a production-scale Jepsen replacement."],
    }
