"""Exhaustive bounded exploration for a small finite state-machine DSL."""

from __future__ import annotations

from collections import deque
from copy import deepcopy
from typing import Any

from .common import integer, json_key, mapping, sequence, string


def _value(expr: Any, state: dict[str, Any]) -> Any:
    if isinstance(expr, str) and expr.startswith("$"):
        name = expr[1:]
        if name not in state:
            raise ValueError(f"expression references unknown state variable: {name}")
        return state[name]
    if isinstance(expr, list):
        return [_value(item, state) for item in expr]
    if not isinstance(expr, dict):
        return expr
    if len(expr) != 1:
        raise ValueError("each expression object must contain exactly one operator")
    op, args = next(iter(expr.items()))
    args = sequence(args, f"expression {op}")
    values = [_value(item, state) for item in args]
    if op == "eq" and len(values) == 2:
        return values[0] == values[1]
    if op == "ne" and len(values) == 2:
        return values[0] != values[1]
    if op in {"lt", "le", "gt", "ge"} and len(values) == 2:
        return {"lt": lambda: values[0] < values[1], "le": lambda: values[0] <= values[1],
                "gt": lambda: values[0] > values[1], "ge": lambda: values[0] >= values[1]}[op]()
    if op == "add" and values:
        return sum(values)
    if op == "sub" and len(values) == 2:
        return values[0] - values[1]
    if op == "mul" and values:
        result = 1
        for item in values:
            result *= item
        return result
    if op == "and":
        return all(values)
    if op == "or":
        return any(values)
    if op == "not" and len(values) == 1:
        return not values[0]
    if op == "implies" and len(values) == 2:
        return (not values[0]) or values[1]
    raise ValueError(f"unsupported expression operator or arity: {op}")


def verify(data: dict[str, Any]) -> dict[str, Any]:
    initial = deepcopy(mapping(data.get("initial"), "initial"))
    transitions = sequence(data.get("transitions"), "transitions")
    invariants = sequence(data.get("invariants", []), "invariants")
    terminal_predicate = data.get("terminal", False)
    max_states = integer(data.get("max_states", 10000), "max_states", minimum=1, maximum=1000000)
    max_depth = integer(data.get("max_depth", 100), "max_depth", minimum=0, maximum=100000)
    checked_transitions: list[dict[str, Any]] = []
    for i, raw in enumerate(transitions):
        transition = mapping(raw, f"transitions[{i}]")
        checked_transitions.append({
            "name": string(transition.get("name", f"transition-{i + 1}"), f"transitions[{i}].name"),
            "when": transition.get("when", True),
            "set": mapping(transition.get("set", {}), f"transitions[{i}].set"),
            "add": mapping(transition.get("add", {}), f"transitions[{i}].add"),
        })
    checked_invariants = []
    for i, raw in enumerate(invariants):
        invariant = mapping(raw, f"invariants[{i}]")
        checked_invariants.append({"name": string(invariant.get("name", f"invariant-{i + 1}"), f"invariants[{i}].name"),
                                   "holds": invariant.get("holds")})

    def enabled(state: dict[str, Any], transition: dict[str, Any]) -> bool:
        return bool(_value(transition["when"], state))

    def apply(state: dict[str, Any], transition: dict[str, Any]) -> dict[str, Any]:
        updated = dict(state)
        changes = {name: _value(expr, state) for name, expr in transition["set"].items()}
        for name, delta in transition["add"].items():
            if name not in state or isinstance(state[name], bool) or not isinstance(state[name], (int, float)):
                raise ValueError(f"add requires numeric existing variable: {name}")
            changes[name] = state[name] + _value(delta, state)
        updated.update(changes)
        return updated

    def check_state(state: dict[str, Any], path: list[str]) -> list[dict[str, Any]]:
        failures = []
        for invariant in checked_invariants:
            if not bool(_value(invariant["holds"], state)):
                failures.append({"invariant": invariant["name"], "state": state, "trace": path})
        return failures

    queue = deque([(initial, 0, [])])
    visited = {json_key(initial)}
    violations = check_state(initial, [])
    transitions_explored = 0
    deadlocks: list[dict[str, Any]] = []
    terminal_states: list[dict[str, Any]] = []
    truncated = False
    while queue:
        state, depth, path = queue.popleft()
        enabled_now = [transition for transition in checked_transitions if enabled(state, transition)]
        if not enabled_now:
            if bool(_value(terminal_predicate, state)):
                terminal_states.append({"state": state, "trace": path})
            else:
                deadlocks.append({"state": state, "trace": path})
        if depth >= max_depth:
            if any(json_key(apply(state, transition)) not in visited for transition in enabled_now):
                truncated = True
            continue
        for transition in enabled_now:
            next_state = apply(state, transition)
            next_path = path + [transition["name"]]
            transitions_explored += 1
            violations.extend(check_state(next_state, next_path))
            key = json_key(next_state)
            if key in visited:
                continue
            if len(visited) >= max_states:
                truncated = True
                continue
            visited.add(key)
            queue.append((next_state, depth + 1, next_path))

    return {
        "status": "violations_found" if violations else ("incomplete" if truncated else "bounded_no_violation"),
        "invariant_violations": violations,
        "reachable_states": len(visited),
        "transitions_explored": transitions_explored,
        "deadlocks": deadlocks,
        "terminal_states": terminal_states,
        "limits": {"max_states": max_states, "max_depth": max_depth, "truncated": truncated},
        "limitations": ["This checks only the supplied finite transition model and invariant expressions; omitted behavior and incorrect models remain unchecked.", "bounded_no_violation is not a proof about an unbounded implementation. State or depth truncation makes the result incomplete.", "A state without enabled transitions is a deadlock unless it satisfies the optional terminal predicate; deadlock classification depends on that model.", "The expression language supports JSON literals, $variable references, eq/ne/lt/le/gt/ge/add/sub/mul/and/or/not/implies; it is not TLA+ or PlusCal."],
    }
