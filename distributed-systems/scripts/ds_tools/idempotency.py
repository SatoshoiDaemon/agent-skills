"""Replay operations to inspect effect-level idempotency and key conflicts."""

from __future__ import annotations

import itertools
from copy import deepcopy
from typing import Any

from .common import integer, json_key, mapping, number, sequence, string


def _validate_effect(effect: dict[str, Any], where: str) -> None:
    kind = effect.get("type")
    if kind not in {"add", "set", "append"}:
        raise ValueError(f"{where}.type must be add, set, or append")
    string(effect.get("field"), f"{where}.field")
    if "value" not in effect:
        raise ValueError(f"{where}.value is required")
    if kind == "add":
        number(effect["value"], f"{where}.value")


def _apply(state: dict[str, Any], effect: dict[str, Any]) -> None:
    kind = effect["type"]
    field = effect["field"]
    if kind == "add":
        state[field] = number(state.get(field, 0), f"state.{field}") + number(effect["value"], "effect.value")
    elif kind == "set":
        state[field] = deepcopy(effect["value"])
    else:
        target = state.setdefault(field, [])
        if not isinstance(target, list):
            raise ValueError(f"state.{field} must be an array for append")
        target.append(deepcopy(effect["value"]))


def _evaluate(ids: list[str], by_id: dict[str, dict[str, Any]], initial: dict[str, Any]) -> dict[str, Any]:
    deduplicated = deepcopy(initial)
    without_deduplication = deepcopy(initial)
    seen_keys: dict[str, str] = {}
    unique_order: list[str] = []
    matching_duplicates = 0
    conflicts: list[dict[str, Any]] = []
    effects_applied: dict[str, int] = {}
    for op_id in ids:
        op = by_id[op_id]
        key = op["key"]
        signature = json_key(op["effect"])
        _apply(without_deduplication, op["effect"])
        if key in seen_keys:
            if seen_keys[key] == signature:
                matching_duplicates += 1
            else:
                conflicts.append({"key": key, "first_effect": seen_keys[key], "repeated_effect": signature, "operation": op_id})
            continue
        seen_keys[key] = signature
        unique_order.append(op_id)
        _apply(deduplicated, op["effect"])
        effects_applied[key] = effects_applied.get(key, 0) + 1
    return {
        "unique_effect_order": unique_order,
        "state_after_deduplication": deduplicated,
        "state_without_deduplication": without_deduplication,
        "effects_per_key": effects_applied,
        "matching_duplicates_suppressed": matching_duplicates,
        "conflicts": conflicts,
        "idempotent_for_matching_replays": not conflicts,
    }


def test(data: dict[str, Any]) -> dict[str, Any]:
    operations = sequence(data.get("operations"), "operations")
    if not operations:
        raise ValueError("operations must not be empty")
    by_id: dict[str, dict[str, Any]] = {}
    for i, raw in enumerate(operations):
        op = mapping(raw, f"operations[{i}]")
        op_id = string(op.get("id"), f"operations[{i}].id")
        key = string(op.get("key"), f"operations[{i}].key")
        effect = mapping(op.get("effect"), f"operations[{i}].effect")
        _validate_effect(effect, f"operations[{i}].effect")
        if op_id in by_id:
            raise ValueError(f"duplicate operation id: {op_id}")
        by_id[op_id] = {"id": op_id, "key": key, "effect": effect}

    raw_sequences = data.get("sequences")
    if raw_sequences is None:
        ids = [op["id"] for op in by_id.values()]
        raw_sequences = [{"name": "input_order_with_replay", "order": ids + ids}]
    raw_sequences = sequence(raw_sequences, "sequences")
    max_permutations = integer(data.get("max_permutations", 120), "max_permutations", minimum=1, maximum=1000)
    initial = mapping(data.get("initial_state", {}), "initial_state")
    scenarios: list[dict[str, Any]] = []

    for i, raw in enumerate(raw_sequences):
        scenario = mapping(raw, f"sequences[{i}]")
        name = string(scenario.get("name", f"scenario-{i + 1}"), f"sequences[{i}].name")
        order = sequence(scenario.get("order"), f"sequences[{i}].order")
        ids = [string(item, f"sequences[{i}].order item") for item in order]
        unknown = sorted(set(ids) - by_id.keys())
        if unknown:
            raise ValueError(f"sequence {name} contains unknown operation id(s): {', '.join(unknown)}")
        scenarios.append({"name": name, "submitted_order": ids, **_evaluate(ids, by_id, initial)})

    permutations_requested = bool(data.get("generate_permutations", False))
    permutations: list[list[str]] = []
    permutation_results: list[dict[str, Any]] = []
    permutation_status = "not_requested"
    if permutations_requested:
        unique_ids = list(by_id)
        count = 1
        for n in range(2, len(unique_ids) + 1):
            count *= n
            if count > max_permutations:
                break
        if count > max_permutations:
            permutation_status = f"skipped_limit_{max_permutations}_exceeded"
        else:
            permutations = [list(p) for p in itertools.permutations(unique_ids)]
            permutation_status = "complete"
            for order in permutations:
                replay_order = order + order
                permutation_results.append({"order": order, "replay_order": replay_order, **_evaluate(replay_order, by_id, initial)})

    return {
        "scenarios": scenarios,
        "generated_permutation_count": len(permutations),
        "permutation_status": permutation_status,
        "permutation_results": permutation_results,
        "limitations": ["The tester models only add, set, and append effects in local memory.", "Different logical operations may be non-commutative; each permutation is compared with its own first-occurrence order.", "It verifies deduplication by key within one scenario; it cannot prove transactional coupling between a real effect and a deduplication ledger, or external API behavior."],
    }
