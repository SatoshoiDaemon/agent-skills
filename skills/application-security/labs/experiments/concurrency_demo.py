#!/usr/bin/env python3
"""Local synthetic demonstration of a check-then-act redemption race."""

from __future__ import annotations

import json
import threading


def unsafe_redemption_demo() -> int:
    state = {"consumed": False}
    barrier = threading.Barrier(2)
    successes: list[bool] = []

    def redeem() -> None:
        was_unused = not state["consumed"]
        barrier.wait(timeout=2)
        if was_unused:
            state["consumed"] = True
            successes.append(True)
        else:
            successes.append(False)

    threads = [threading.Thread(target=redeem) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=3)
    return sum(successes)


def atomic_redemption_demo() -> int:
    state = {"consumed": False}
    lock = threading.Lock()
    barrier = threading.Barrier(2)
    successes: list[bool] = []

    def redeem() -> None:
        barrier.wait(timeout=2)
        with lock:
            if state["consumed"]:
                successes.append(False)
            else:
                state["consumed"] = True
                successes.append(True)

    threads = [threading.Thread(target=redeem) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=3)
    return sum(successes)


if __name__ == "__main__":
    print(json.dumps({"fixture": "synthetic-one-time-redemption", "unsafe_successes": unsafe_redemption_demo(), "atomic_successes": atomic_redemption_demo(), "expected_invariant": "at most one successful redemption", "limitations": ["In-memory single-process illustration only", "Does not prove database isolation, multi-instance locks, crash recovery, idempotency, or production behavior"]}, indent=2))
