import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import obs_kit  # noqa: E402


class LogTests(unittest.TestCase):
    def test_log_analysis_groups_and_correlates(self):
        records = [
            {"timestamp": "2026-01-01T00:00:00Z", "level": "error", "message": "failed for order 1234", "request_id": "r1"},
            {"timestamp": "2026-01-01T00:00:10Z", "level": "error", "message": "failed for order 5678", "request_id": "r1"},
        ]
        result = obs_kit.analyze_logs(records)
        self.assertEqual(result["records"], 2)
        self.assertEqual(result["top_signatures"][0]["count"], 2)
        self.assertEqual(result["correlations"][0]["record_indexes"], [0, 1])
        self.assertIn("period_comparison", result["time"])

    def test_log_audit_flags_sensitive_field_and_missing_timestamp(self):
        result = obs_kit.audit_logs([{"level": "info", "message": "login", "email": "user@example.test"}])
        kinds = {item["kind"] for item in result["findings"]}
        self.assertIn("potentially_sensitive_field", kinds)
        self.assertIn("missing_or_unparseable_timestamp", kinds)
        self.assertIn("heuristic_notice", result)

    def test_input_size_limit_fails_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "large.jsonl"
            source.write_bytes(b"12345678901")
            with mock.patch.object(obs_kit, "MAX_INPUT_BYTES", 10):
                with self.assertRaisesRegex(obs_kit.InputError, "input limit"):
                    obs_kit.read_text(str(source))


class CalculationTests(unittest.TestCase):
    def test_cost_estimator_applies_sampling_compression_and_replica(self):
        result = obs_kit.estimate_cost({
            "logs": {"events_per_second": 1, "avg_bytes_per_event": 1000},
            "retention_days": 30,
            "compression_ratio": 0.5,
            "replication_factor": 2,
        })
        self.assertAlmostEqual(result["raw_gb_per_day"], 0.0864)
        self.assertAlmostEqual(result["estimated_retained_storage_gb"], 2.592)

    def test_cardinality_separates_observed_and_potential(self):
        data = {
            "dimensions": [
                {"name": "route", "potential_values": 10},
                {"name": "user_id", "distinct_observed": 2, "potential_values": 100000, "unbounded": True},
            ],
            "records": [{"route": "/a", "user_id": "u1"}, {"route": "/a", "user_id": "u2"}],
        }
        result = obs_kit.analyze_cardinality(data)
        self.assertEqual(result["observed_combinations"], 2)
        self.assertEqual(result["theoretical_combinations"], 1_000_000)
        self.assertIn("user_id", result["unbounded_suspected_dimensions"])

    def test_cardinality_accepts_declared_values_without_records(self):
        result = obs_kit.analyze_cardinality({"dimensions": [{"name": "route", "values": ["/a", "/b"]}]})
        self.assertEqual(result["dimensions"][0]["distinct_observed"], 2)
        self.assertEqual(result["theoretical_combinations"], 2)

    def test_slo_calculates_budget_and_burn(self):
        result = obs_kit.calculate_slo({"target": 0.99, "total_events": 10000, "bad_events": 100})
        self.assertAlmostEqual(result["allowed_bad_events_at_current_denominator"], 100)
        self.assertEqual(result["budget_remaining_events"], 0)
        self.assertAlmostEqual(result["burn_rate"], 1)

    def test_slo_rejects_invalid_denominator(self):
        with self.assertRaises(obs_kit.InputError):
            obs_kit.calculate_slo({"target": 0.99, "total_events": 10, "bad_events": 11})

    def test_slo_compares_multiple_targets(self):
        result = obs_kit.calculate_slo({"targets": [0.99, 0.999], "total_events": 10000, "bad_events": 20})
        self.assertEqual(len(result["target_comparison"]), 2)
        self.assertEqual(result["target_comparison"][0]["allowed_bad_events"], 100)
        self.assertEqual(result["target_comparison"][1]["allowed_bad_events"], 10)
        self.assertEqual(result["target_comparison"][1]["budget_overrun_events"], 10)


class TraceAndAlertTests(unittest.TestCase):
    def test_trace_reconstructs_parent_child_chain(self):
        result = obs_kit.analyze_traces({"spans": [
            {"trace_id": "t1", "span_id": "root", "name": "request", "start_time": 0, "end_time": 5},
            {"trace_id": "t1", "span_id": "db", "parent_span_id": "root", "name": "query", "start_time": 1, "end_time": 3, "status": "error"},
        ]})
        self.assertEqual(result["trace_count"], 1)
        self.assertEqual(result["error_spans"], 1)
        self.assertAlmostEqual(result["longest_parent_child_chain_estimate_seconds"], 7)

    def test_trace_detects_missing_parent(self):
        result = obs_kit.analyze_traces({"spans": [{"span_id": "child", "parent_span_id": "missing", "start": 1, "end": 2}]})
        self.assertEqual(result["missing_parent_span_ids"], ["child"])

    def test_alert_hysteresis_reduces_transition_noise(self):
        result = obs_kit.evaluate_alerts({
            "series": [{"timestamp": i, "value": value} for i, value in enumerate([6, 4, 2])],
            "policy": {"threshold": 5, "resolve_threshold": 3, "operator": "gt"},
        })
        self.assertEqual(result["alert_notifications"], 1)
        self.assertEqual(result["final_state"], "ok")
        self.assertEqual(result["state_transitions"], 2)

    def test_alerts_allow_negative_gauge_values(self):
        result = obs_kit.evaluate_alerts({"series": [{"value": -2}], "policy": {"threshold": -1, "operator": "lt"}})
        self.assertEqual(result["final_state"], "alert")

    def test_alert_rate_mode_handles_first_sample_and_counter_reset(self):
        result = obs_kit.evaluate_alerts({
            "series": [
                {"timestamp": 0, "value": 100},
                {"timestamp": 10, "value": 130},
                {"timestamp": 20, "value": 5},
                {"timestamp": 30, "value": 35},
            ],
            "policy": {"mode": "rate", "threshold": 2, "operator": "gt"},
        })
        self.assertIsNone(result["results"][0]["value"])
        self.assertEqual(result["results"][1]["value"], 3)
        self.assertIsNone(result["results"][2]["value"])
        self.assertEqual(result["results"][3]["value"], 3)

    def test_alert_policy_configurations_can_be_compared(self):
        result = obs_kit.evaluate_alerts({
            "series": [{"value": 4}, {"value": 8}],
            "policies": [
                {"name": "old", "policy": {"threshold": 5, "operator": "gt"}},
                {"name": "new", "policy": {"threshold": 9, "operator": "gt"}},
            ],
        })
        self.assertEqual(result["policy_count"], 2)
        self.assertEqual(result["configuration_comparison"][0]["notifications"], 1)
        self.assertEqual(result["configuration_comparison"][1]["notifications"], 0)


class AssessmentTests(unittest.TestCase):
    def test_assessment_does_not_invent_maturity_score_or_stack(self):
        result = obs_kit.assess_observability({"system": {
            "type": "small API",
            "existing_signals": {"host_metrics": "CPU, memory, request count"},
            "questions": [{"question": "Can users complete signup?", "available_evidence": ["signup outcome counter"]}],
        }})
        self.assertEqual(len(result["covered_questions"]), 1)
        self.assertNotIn("maturity_score", result)
        self.assertTrue(result["resources_not_justified_by_this_input"])

    def test_coverage_marks_inventory_gaps_as_potential(self):
        result = obs_kit.audit_instrumentation({"operations": [{"name": "payment", "criticality": "high", "signals": {"outcome": "counter"}}]})
        self.assertEqual(result["operations_reviewed"], 1)
        self.assertEqual(result["operations"][0]["status"], "review_gaps")
        self.assertIn("not source-code inspection", result["heuristic_notice"])

    def test_timeline_preserves_source_and_unknown_timestamp(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "one.jsonl"
            second = Path(directory) / "two.jsonl"
            first.write_text(json.dumps({"timestamp": "2026-01-01T00:00:00Z", "message": "a"}) + "\n", encoding="utf-8")
            second.write_text(json.dumps({"message": "unknown"}) + "\n", encoding="utf-8")
            result = obs_kit.build_timeline([str(first), str(second)])
        self.assertEqual(result["event_count"], 2)
        self.assertEqual(result["uncertain_timestamp_count"], 1)
        self.assertEqual(result["events"][0]["source"], str(first))


if __name__ == "__main__":
    unittest.main()
