import argparse
import http.server
import pathlib
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import perfkit


class PerfkitTests(unittest.TestCase):
    def test_percentiles_and_latency_sample_warnings(self):
        self.assertEqual(perfkit.percentile([1.0, 2.0, 3.0], 0.5), 2.0)
        self.assertEqual(perfkit.percentile([1.0, 2.0, 3.0], 0.25), 1.5)
        report = perfkit.latency_report([0.01, 0.02, 0.03])
        self.assertEqual(report["count"], 3)
        self.assertAlmostEqual(report["tail_amplification_p99_over_p50"],
                               report["percentiles"]["p99"] / report["percentiles"]["p50"])
        self.assertTrue(any("p99.9" in note for note in report["sample_sufficiency_notes"]))

    def test_comparison_practicality_and_direction(self):
        good = perfkit.compare_samples([10.0] * 40, [8.0] * 40, iterations=200, min_change_pct=3)
        self.assertEqual(good["verdict"], "improved")
        self.assertLess(good["oriented_median_change_ci_95"]["high"], 0)
        self.assertIsNone(good["effect_size_cohens_d_oriented"])
        high_is_good = perfkit.compare_samples([10.0] * 40, [12.0] * 40,
                                               direction="higher", iterations=200)
        self.assertEqual(high_is_good["verdict"], "improved")
        zero_baseline = perfkit.compare_samples([0.0] * 40, [2.0] * 40,
                                                direction="higher", iterations=200)
        self.assertIsNone(zero_baseline["speedup_candidate_over_baseline"])
        same = perfkit.compare_samples([10.0, 10.5, 9.5] * 5, [10.0, 10.5, 9.5] * 5, iterations=200)
        self.assertEqual(same["verdict"], "inconclusive")

    def test_capacity_formulas_and_validation(self):
        self.assertEqual(perfkit.capacity_little(20, 0.5)["average_items_in_system"], 10)
        self.assertAlmostEqual(perfkit.capacity_amdahl(0.9, 10)["speedup"], 5.26315789, places=6)
        self.assertEqual(perfkit.capacity_gustafson(0.1, 10)["scaled_speedup"], 9.1)
        self.assertAlmostEqual(perfkit.capacity_usl(4, 0, 0)["relative_capacity"], 4)
        self.assertEqual(perfkit.workers_for_target(100, 0.01, 0.5)["minimum_idealized_workers"], 2)
        self.assertEqual(perfkit.capacity_throughput(500, 10)["throughput_per_second"], 50)
        self.assertEqual(perfkit.capacity_backlog(10, 4, 5, queue_capacity=12)["rejected_or_overflow_work"], 18)
        self.assertEqual(perfkit.capacity_processing(100, 0.02, 4)["idealized_wall_seconds"], 0.5)
        self.assertEqual(perfkit.capacity_memory(100, 20, 4)["estimated_total_memory_bytes"], 180)
        with self.assertRaises(ValueError):
            perfkit.capacity_little(-1, 2)
        with self.assertRaises(ValueError):
            perfkit.capacity_usl(float("nan"), 0, 0)

    def test_folded_and_speedscope_profiles(self):
        folded = perfkit.parse_folded("root;work;leaf 7\nroot;other 3\n")
        by_name = {row["function"]: row for row in folded["functions"]}
        self.assertEqual(by_name["root"]["inclusive_samples"], 10)
        self.assertEqual(by_name["work"]["exclusive_samples"], 0)
        self.assertEqual(by_name["leaf"]["exclusive_samples"], 7)
        self.assertEqual(folded["top_sampled_paths"][0]["stack"], ["root", "work", "leaf"])
        speed = perfkit.parse_speedscope({"shared": {"frames": [{"name": "root"}, {"name": "leaf"}]},
                                         "profiles": [{"type": "sampled", "samples": [[0], [0, 1]], "weights": [2, 3]}]})
        names = {row["function"]: row for row in speed["functions"]}
        self.assertEqual(names["root"]["inclusive_samples"], 5)
        self.assertEqual(names["leaf"]["exclusive_samples"], 3)

    def test_v8_and_chrome_trace_profiles(self):
        v8 = {"startTime": 0, "nodes": [
            {"id": 1, "callFrame": {"functionName": "root"}, "children": [2]},
            {"id": 2, "callFrame": {"functionName": "hot"}, "hitCount": 1}],
            "samples": [2, 2], "timeDeltas": [5, 7]}
        profile = perfkit.parse_v8_profile(v8)
        names = {row["function"]: row for row in profile["functions"]}
        self.assertEqual(names["root"]["inclusive_samples"], 12)
        self.assertEqual(names["hot"]["exclusive_samples"], 12)
        trace = perfkit.parse_chrome_trace({"traceEvents": [
            {"ph": "X", "name": "Task", "dur": 4000}, {"ph": "B", "name": "ignored"}]})
        self.assertEqual(trace["events"][0]["duration_ms_sum"], 4)
        self.assertEqual(trace["ignored_event_count"], 1)

    def test_memory_series_and_snapshot_candidates(self):
        with tempfile.TemporaryDirectory() as temp:
            path = pathlib.Path(temp) / "memory.csv"
            path.write_text("time_seconds,rss_bytes,allocated_bytes,gc_phase\n0,100,10,\n1,150,20,\n2,200,30,post_gc\n")
            report = perfkit.analyze_memory_series(str(path))
        self.assertTrue(report["growth_candidate"])
        self.assertEqual(report["linear_rss_slope_bytes_per_second"], 50)
        self.assertEqual(report["last_post_gc_rss_bytes"], 200)
        comp = perfkit.compare_memory_snapshots({"objects": [{"name": "A", "count": 2, "bytes": 100}]},
                                               {"objects": [{"name": "A", "count": 3, "bytes": 160}]})
        self.assertEqual(comp["objects"][0]["bytes_delta"], 60)

    def test_budget_efficiency_and_environment_privacy(self):
        budget = perfkit.check_budget({"latency.p99": {"max": 0.2}, "throughput": {"min": 100}},
                                      {"latency": {"p99": 0.1}, "throughput": 120})
        self.assertTrue(budget["passed"])
        invalid_budget = perfkit.check_budget({"x": {"min": 5, "max": 2}}, {"x": 3})
        self.assertFalse(invalid_budget["passed"])
        self.assertEqual(invalid_budget["checks"][0]["status"], "invalid")
        efficiency = perfkit.analyze_efficiency({"operations": 10, "wall_seconds": 2, "cpu_seconds": 1,
                                                 "peak_memory_bytes": 1000, "cpu_hour_price": 3.6,
                                                 "forecast_operations": 100, "network_bytes": 1024 ** 3,
                                                 "egress_price_per_gib": 2, "currency": "USD"})
        self.assertEqual(efficiency["throughput_operations_per_second"], 5)
        self.assertAlmostEqual(efficiency["estimated_cpu_cost_per_operation"], 0.0001)
        self.assertAlmostEqual(efficiency["projected_cpu_cost_for_forecast"], 0.01)
        self.assertAlmostEqual(efficiency["estimated_egress_cost_per_operation"], 0.2)
        self.assertAlmostEqual(efficiency["projected_known_variable_cost_for_forecast"], 20.01)
        with self.assertRaisesRegex(ValueError, "currency is required"):
            perfkit.analyze_efficiency({"operations": 1, "wall_seconds": 1, "cpu_seconds": 1,
                                        "cpu_hour_price": 1})
        env = perfkit.inspect_environment()
        self.assertNotIn("environment", env)
        self.assertIn("cpus_available_to_process", env)

    def test_command_benchmark_repeats_and_records_failures(self):
        report = perfkit.run_benchmark([sys.executable, "-c", "pass"], 0, 2, 5)
        self.assertEqual(report["runs_succeeded"], 2)
        self.assertEqual(len(report["samples_seconds"]), 2)
        self.assertEqual(perfkit.safe_command_argv(["app", "--api-key", "sensitive", "--token=hidden"]),
                         ["app", "--api-key", "[REDACTED]", "--token=[REDACTED]"])
        self.assertEqual(perfkit.safe_command_argv(["curl", "https://user:pass@example.test/?token=hidden"]),
                         ["curl", "https://[REDACTED]@example.test/?token=[REDACTED]"])
        failed = perfkit.run_benchmark([sys.executable, "-c", "raise SystemExit(3)"], 0, 1, 5)
        self.assertEqual(failed["runs_failed"], 1)
        self.assertTrue(failed["failures"])

    def test_load_generator_remote_guard_and_local_open_loop(self):
        args = argparse.Namespace(url="http://203.0.113.8/", allow_remote=False, duration=1,
                                  rate=1, concurrency=1, max_requests=1, timeout=1, mode="open-loop")
        with self.assertRaisesRegex(ValueError, "non-loopback"):
            perfkit.run_load(args)

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/redirect":
                    self.send_response(302)
                    self.send_header("Location", "http://203.0.113.9/")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                self.send_response(204)
                self.end_headers()

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            args.url = f"http://127.0.0.1:{server.server_port}/"
            status, _, error = perfkit.one_http_request(args.url + "redirect", 1)
            self.assertEqual(status, 302)
            self.assertIsNone(error)
            args.duration, args.rate, args.concurrency, args.max_requests = 0.2, 10, 2, 2
            result = perfkit.run_load(args)
            self.assertEqual(result["offered_requests"], 2)
            self.assertEqual(result["completed_requests"], 2)
            self.assertEqual(result["observed_request_error_rate"], 0)
        finally:
            server.shutdown()
            server.server_close()

    def test_load_limits_fail_closed(self):
        args = argparse.Namespace(url="http://127.0.0.1/", allow_remote=False, duration=121,
                                  rate=1, concurrency=1, max_requests=1, timeout=1, mode="open-loop")
        with self.assertRaisesRegex(ValueError, "duration"):
            perfkit.run_load(args)

    def test_all_lab_experiments_smoke(self):
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments"))
        import performance_lab
        for name, runner in performance_lab.RUNNERS.items():
            with self.subTest(experiment=name):
                report = runner(100, 1)
                self.assertIn("hypothesis", report)
                self.assertIn("results", report)
                if name == "statistical-inconclusive":
                    self.assertEqual(report["results"]["comparison"]["verdict"], "inconclusive")


if __name__ == "__main__":
    unittest.main()
