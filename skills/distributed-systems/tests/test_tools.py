from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from ds_tools import capacity, consistency, failure_matrix, faults, idempotency, partitioning, queueing, retry, state_machine

class FaultSimulatorTests(unittest.TestCase):
    def test_seeded_run_is_repeatable_and_partition_drops_cross_group_message(self) -> None:
        config = {
            "seed": 4,
            "duration": 10,
            "messages": [
                {"id": "ok", "src": "a", "dst": "b", "at": 0},
                {"id": "cut", "src": "a", "dst": "b", "at": 2},
            ],
            "partitions": [{"start": 1, "end": 3, "groups": [["a"], ["b"]], "mode": "drop"}],
        }
        first = faults.simulate(config)
        self.assertEqual(first, faults.simulate(config))
        self.assertEqual([item["id"] for item in first["deliveries"]], ["ok"])
        self.assertEqual(first["dropped"][0]["reason"], "partition")

    def test_invalid_probability_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "at most 1"):
            faults.simulate({"messages": [], "links": {"a->b": {"drop_probability": 1.1}}})

    def test_process_crash_and_recovery_defer_are_modeled_explicitly(self) -> None:
        result = faults.simulate({
            "duration": 10,
            "base_delay": 2,
            "messages": [
                {"id": "source-down", "src": "a", "dst": "b", "at": 1},
                {"id": "destination-down", "src": "b", "dst": "c", "at": 1},
            ],
            "process_failures": [
                {"node": "a", "start": 0, "mode": "crash-stop"},
                {"node": "c", "start": 2, "end": 5, "mode": "crash-recovery", "recovery_mode": "defer"},
            ],
        })
        self.assertEqual(result["dropped"][0]["reason"], "source_process_down")
        self.assertEqual(result["deliveries"][0]["id"], "destination-down")
        self.assertEqual(result["deliveries"][0]["delivered_at"], 5)


class QueueSimulatorTests(unittest.TestCase):
    def test_lost_ack_redelivers_and_local_dedupe_suppresses_repeated_effect(self) -> None:
        result = queueing.simulate({
            "messages": [{"id": "m1", "at": 0, "service_time": 1, "ack_failures": 1}],
            "visibility_timeout": 2,
            "max_attempts": 3,
            "deduplicate_effects": True,
        })
        self.assertEqual(result["deliveries"], 2)
        self.assertEqual(result["effects_applied"], 1)
        self.assertEqual(result["duplicate_effects_suppressed"], 1)
        self.assertEqual(result["acked"], 1)

    def test_backpressure_can_reject_when_backlog_is_full(self) -> None:
        result = queueing.simulate({
            "messages": [{"id": "a", "at": 0, "service_time": 5}, {"id": "b", "at": 0, "service_time": 1}],
            "max_backlog": 1,
            "producer_mode": "reject",
            "visibility_timeout": 10,
        })
        self.assertEqual(result["accepted"], 1)
        self.assertEqual(result["rejected"], 1)


class IdempotencyTests(unittest.TestCase):
    def test_replay_is_suppressed_and_key_payload_conflict_is_reported(self) -> None:
        result = idempotency.test({
            "initial_state": {"n": 0},
            "operations": [
                {"id": "one", "key": "k", "effect": {"type": "add", "field": "n", "value": 1}},
                {"id": "replay", "key": "k", "effect": {"type": "add", "field": "n", "value": 1}},
                {"id": "conflict", "key": "k", "effect": {"type": "add", "field": "n", "value": 2}},
            ],
            "sequences": [{"name": "test", "order": ["one", "replay", "conflict"]}],
            "generate_permutations": True,
        })
        scenario = result["scenarios"][0]
        self.assertEqual(scenario["state_after_deduplication"]["n"], 1)
        self.assertEqual(scenario["state_without_deduplication"]["n"], 4)
        self.assertEqual(len(scenario["conflicts"]), 1)
        self.assertEqual(scenario["matching_duplicates_suppressed"], 1)
        self.assertEqual(result["generated_permutation_count"], 6)
        self.assertFalse(scenario["idempotent_for_matching_replays"])


class ConsistencyTests(unittest.TestCase):
    def test_sequential_history_can_pass_while_linearizability_fails(self) -> None:
        history = [
            {"id": "w1", "client": "A", "start": 0, "end": 1, "type": "write", "key": "x", "value": 1},
            {"id": "w2", "client": "B", "start": 2, "end": 3, "type": "write", "key": "x", "value": 2},
            {"id": "r1", "client": "A", "start": 4, "end": 5, "type": "read", "key": "x", "result": 1},
        ]
        self.assertTrue(consistency.check({"model": "sequential", "history": history})["valid"])
        self.assertFalse(consistency.check({"model": "linearizability", "history": history})["valid"])

    def test_incompatible_read_is_rejected(self) -> None:
        result = consistency.check({"initial_state": {"x": 0}, "history": [
            {"id": "read", "start": 0, "end": 1, "type": "read", "key": "x", "result": 3},
        ]})
        self.assertFalse(result["valid"])

    def test_search_limit_is_reported_as_incomplete(self) -> None:
        result = consistency.check({
            "max_search_states": 1,
            "history": [{"id": "write", "start": 0, "end": 1, "type": "write", "value": 1}],
        })
        self.assertEqual(result["status"], "incomplete")
        self.assertIsNone(result["valid"])


class PartitioningTests(unittest.TestCase):
    def test_rendezvous_moves_less_than_modulo_hash_when_adding_a_shard(self) -> None:
        result = partitioning.analyze({
            "old_shards": 4,
            "new_shards": 5,
            "keys": [f"key-{i}" for i in range(200)],
            "strategies": ["hash", "rendezvous"],
        })
        reports = {item["strategy"]: item for item in result["reports"]}
        self.assertLess(reports["rendezvous"]["moved_key_count"], reports["hash"]["moved_key_count"])


class RetryAndCapacityTests(unittest.TestCase):
    def test_retry_schedule_is_seeded_and_budget_bounds_extra_attempts(self) -> None:
        config = {"seed": 9, "requests": 20, "initial_rate_per_second": 20, "outage_duration": 3,
                  "max_attempts": 5, "base_delay": 0.2, "max_delay": 2, "jitter": "full",
                  "retry_budget_fraction": 1}
        first = retry.analyze(config)
        self.assertEqual(first, retry.analyze(config))
        self.assertLessEqual(first["retry_attempts"], 20)

    def test_capacity_computes_stable_rate_and_recovery(self) -> None:
        result = capacity.calculate({
            "arrival_rate_per_second": 60,
            "concurrency": 20,
            "mean_service_time_seconds": 0.2,
            "backlog_messages": 1000,
            "recovery_capacity_per_second": 110,
        })
        self.assertTrue(result["steady_state_stable_under_inputs"])
        self.assertEqual(result["estimated_drain_seconds"], 20)


class StateMachineTests(unittest.TestCase):
    def test_invariant_violation_has_trace(self) -> None:
        result = state_machine.verify({
            "initial": {"count": 0},
            "transitions": [{"name": "decrement", "add": {"count": -1}}],
            "invariants": [{"name": "nonnegative", "holds": {"ge": ["$count", 0]}}],
        })
        self.assertEqual(result["status"], "violations_found")
        self.assertEqual(result["invariant_violations"][0]["trace"], ["decrement"])

    def test_state_limit_marks_exploration_incomplete(self) -> None:
        result = state_machine.verify({
            "initial": {"n": 0},
            "transitions": [{"name": "increment", "add": {"n": 1}}],
            "invariants": [{"name": "positive", "holds": {"ge": ["$n", 0]}}],
            "max_states": 2,
        })
        self.assertEqual(result["status"], "incomplete")

    def test_terminal_predicate_distinguishes_expected_end_state_from_deadlock(self) -> None:
        result = state_machine.verify({
            "initial": {"done": True},
            "terminal": {"eq": ["$done", True]},
            "transitions": [],
        })
        self.assertEqual(result["terminal_states"], [{"state": {"done": True}, "trace": []}])
        self.assertEqual(result["deadlocks"], [])


class FailureMatrixTests(unittest.TestCase):
    def test_unresolved_responses_are_not_invented(self) -> None:
        result = failure_matrix.generate({
            "components": [{"name": "db", "critical_invariants": ["one write"]}],
            "failures": [{"mode": "crash", "component": "db"}],
        })
        self.assertEqual(result["unresolved_row_count"], 1)
        self.assertEqual(result["rows"][0]["recovery_mechanism"], "unspecified")


class CliTests(unittest.TestCase):
    def test_cli_emits_structured_json_for_success_and_bad_input(self) -> None:
        success = subprocess.run(
            [sys.executable, "-m", "ds_tools", "capacity"],
            cwd=SCRIPT_DIR,
            input=json.dumps({"arrival_rate_per_second": 1, "concurrency": 1, "mean_service_time_seconds": 1}),
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(success.returncode, 0, success.stdout + success.stderr)
        self.assertEqual(json.loads(success.stdout)["tool"], "capacity")

        failure = subprocess.run(
            [sys.executable, "-m", "ds_tools", "capacity"],
            cwd=SCRIPT_DIR,
            input=json.dumps({"arrival_rate_per_second": 1, "concurrency": 0, "mean_service_time_seconds": 1}),
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(failure.returncode, 2)
        self.assertIn("error", json.loads(failure.stdout))


if __name__ == "__main__":
    unittest.main()
