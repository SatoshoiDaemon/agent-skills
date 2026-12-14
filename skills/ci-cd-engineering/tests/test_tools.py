from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from cicd_tools import analyze, cost, executions, github_actions


def pipeline(jobs: list[dict], *, workflow_id: str = "ci", triggers: list | None = None) -> dict:
    return {"schema_version": "1.0", "provider": "github-actions", "workflows": [
        {"id": workflow_id, "name": workflow_id,
         "triggers": [{"event": "pull_request"}] if triggers is None else triggers,
         "permissions": {"contents": "read"}, "jobs": jobs}
    ]}


def job(job_id: str, duration: float | None, *, needs: list[str] | None = None, kind: str = "hosted",
        multiplier: float | None = 1, count: int | None = 1, max_parallel: int | None = None,
        steps: list | None = None, **extra) -> dict:
    return {"id": job_id, "needs": needs or [], "duration_min": duration,
            "runs_on": {"kind": kind, "label": "runner", "billing_multiplier": multiplier},
            "matrix": {"count": count, "max_parallel": max_parallel}, "steps": steps or [], **extra}


class GithubActionsAdapterTests(unittest.TestCase):
    def test_safe_loader_preserves_on_key_triggers_and_matrix(self) -> None:
        parsed = github_actions.load(ROOT / "tests/fixtures/valid/simple.yml")
        workflow = parsed["workflows"][0]
        self.assertEqual(parsed["provider"], "github-actions")
        self.assertIn("pull_request", {item["event"] for item in workflow["triggers"]})
        package = next(item for item in workflow["jobs"] if item["id"] == "package")
        self.assertEqual(package["matrix"], {"count": 2, "max_parallel": 1})
        checkout = workflow["jobs"][0]["steps"][0]
        self.assertTrue(checkout["pinned_to_sha"])
        self.assertFalse(checkout["with"]["persist-credentials"])

    def test_self_hosted_labels_are_not_provider_billed_minutes(self) -> None:
        runner = github_actions._runner(["self-hosted", "linux"])
        self.assertEqual(runner["kind"], "self-hosted")
        self.assertEqual(runner["billing_multiplier"], 0.0)

    def test_duplicate_yaml_keys_fail_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate YAML key"):
            github_actions.load(ROOT / "tests/fixtures/invalid/duplicate-key.yml")

    def test_yaml_merge_keys_are_rejected_with_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "merge.yml"
            path.write_text("defaults: &defaults\n  runs-on: ubuntu-latest\non: push\njobs:\n  test:\n    <<: *defaults\n    steps:\n      - run: true\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "merge keys are unsupported"):
                github_actions.load(path)

    def test_dynamic_matrix_is_unknown_not_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dynamic.yml"
            path.write_text("name: dynamic\non: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    strategy:\n      matrix:\n        os: ${{ fromJSON(inputs.os) }}\n    steps:\n      - run: true\n", encoding="utf-8")
            parsed = github_actions.load(path)
        self.assertIsNone(parsed["workflows"][0]["jobs"][0]["matrix"]["count"])


class PipelineAnalysisTests(unittest.TestCase):
    def test_critical_path_and_dependency_edges(self) -> None:
        result = analyze.analyze(pipeline([job("lint", 3), job("unit", 12), job("package", 4, needs=["lint", "unit"])]))
        graph = result["workflows"][0]
        self.assertEqual(graph["critical_path"]["minutes_lower_bound"], 16)
        self.assertEqual(graph["critical_path"]["jobs"], ["unit", "package"])
        self.assertTrue(graph["valid_dag"])
        self.assertEqual(graph["bottlenecks"][0]["job"], "unit")

    def test_cycle_and_missing_dependency_are_confirmed(self) -> None:
        cycle = json.loads((ROOT / "tests/fixtures/invalid/cycle.json").read_text(encoding="utf-8"))
        result = analyze.analyze(cycle)
        self.assertFalse(result["workflows"][0]["valid_dag"])
        self.assertIn("dependency_cycle", [finding["code"] for finding in result["diagnostics"]["confirmed_violations"]])
        missing = analyze.analyze(pipeline([job("test", 4, needs=["compile"])]))
        self.assertIn("invalid_dependency", [finding["code"] for finding in missing["diagnostics"]["confirmed_violations"]])

    def test_repeated_work_is_a_heuristic_not_a_violation(self) -> None:
        same = {"kind": "run", "run_sha256": "abc", "run_category": "test"}
        result = analyze.analyze(pipeline([job("a", 4, steps=[same]), job("b", 5, steps=[same])]))
        self.assertIn("repeated_commands", [finding["code"] for finding in result["diagnostics"]["heuristic_suggestions"]])
        self.assertFalse(result["diagnostics"]["confirmed_violations"])

    def test_artifact_digest_checks_do_not_claim_unknown_provenance_as_fact(self) -> None:
        result = analyze.analyze(pipeline([
            job("build", 4, artifacts={"produces": [{"name": "image", "immutable": True}]}),
            job("deploy", 2, needs=["build"], deploys=True,
                artifacts={"consumes": [{"name": "image", "verified_digest": False}]})
        ]))
        codes = {finding["code"] for finding in result["diagnostics"]["potential_risks"]}
        self.assertIn("artifact_digest_not_verified", codes)
        self.assertIn("artifact_provenance_unmodeled", {finding["code"] for finding in result["diagnostics"]["insufficient_information"]})

    def test_artifact_digest_mismatch_is_a_confirmed_violation(self) -> None:
        result = analyze.analyze(pipeline([
            job("build", 4, artifacts={"produces": [{"name": "image", "digest": "sha256:aaa", "immutable": True}]}),
            job("deploy", 2, needs=["build"], deploys=True,
                artifacts={"consumes": [{"name": "image", "digest": "sha256:bbb", "verified_digest": True}]})
        ]))
        findings = result["diagnostics"]["confirmed_violations"]
        self.assertIn("artifact_digest_mismatch", [finding["code"] for finding in findings])

    def test_unresolved_local_reusable_workflow_is_insufficient_information(self) -> None:
        result = analyze.analyze(pipeline([job("deploy", 2, calls_workflow="./.github/workflows/shared.yml")]))
        self.assertIn("unresolved_local_workflow", [finding["code"] for finding in result["diagnostics"]["insufficient_information"]])
        self.assertFalse(result["diagnostics"]["confirmed_violations"])

    def test_affected_components_returns_unmatched_paths(self) -> None:
        result = analyze.affected_components(["api/a.py", "README.md"], [{"name": "api", "paths": ["api/**"]}])
        self.assertEqual(result["components"], ["api"])
        self.assertEqual(result["unmatched_paths"], ["README.md"])

    def test_provider_support_fails_clearly(self) -> None:
        with self.assertRaisesRegex(ValueError, "no adapter or provider capability"):
            analyze.validate_pipeline({"schema_version": "1.0", "provider": "gitlab", "workflows": []})

    def test_github_self_hosted_runner_billing_is_not_misrepresented(self) -> None:
        p = pipeline([job("own", 5, kind="self-hosted", multiplier=1)])
        with self.assertRaisesRegex(ValueError, "billing_multiplier must be 0"):
            analyze.validate_pipeline(p)

    def test_disjoint_literal_branches_are_not_reported_as_overlapping(self) -> None:
        p = pipeline([job("a", 1)], triggers=[{"event": "push", "branches": ["main"]}])
        p["workflows"].append({"id": "release", "name": "release", "triggers": [{"event": "push", "branches": ["release"]}],
                                "permissions": {"contents": "read"}, "jobs": [job("b", 1)]})
        result = analyze.analyze(p)
        self.assertNotIn("overlapping_triggers", [finding["code"] for finding in result["diagnostics"]["heuristic_suggestions"]])

    def test_yaml_artifact_actions_are_reported_as_unmodeled_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "artifact.yml"
            path.write_text("name: artifact\non: push\npermissions:\n  contents: read\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/upload-artifact@v4\n        with:\n          name: build-output\n          path: dist/**\n      - uses: actions/download-artifact@v4\n        with:\n          name: build-output\n", encoding="utf-8")
            result = analyze.analyze(github_actions.load(path))
        self.assertIn("artifact_integrity_unmodeled", [finding["code"] for finding in result["diagnostics"]["insufficient_information"]])


class BudgetTests(unittest.TestCase):
    def model(self, p: dict, workloads: list[dict], **extra) -> dict:
        for workload in workloads:
            workload.setdefault("trigger", p["workflows"][0]["triggers"][0]["event"] if p["workflows"][0]["triggers"] else "pull_request")
            workload.setdefault("attempt_multiplier", 1.0)
            workload.setdefault("cancelled_fraction", 0.0)
            workload.setdefault("cancelled_runtime_fraction", 0.0)
            workload.setdefault("queue_wait_min", 0.0)
        return {"pipeline": p, "workloads": workloads, "workflow_inventory_complete": True,
                "unexpected_reserve_fraction": 0, **extra}

    def test_budget_gate_rejects_projection_above_2000_minutes(self) -> None:
        p = pipeline([job("build", 20)])
        result = cost.estimate(self.model(p, [{"id": "pull-requests", "workflow": "ci", "events_per_month": 100}]))
        self.assertEqual(result["budget"]["gate"], "pass")
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 2000)
        p = pipeline([job("build", 20.1)])
        result = cost.estimate(self.model(p, [{"id": "pull-requests", "workflow": "ci", "events_per_month": 100}]))
        self.assertEqual(result["budget"]["gate"], "fail")
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 2100)

    def test_provider_billing_rounding_differs_from_consumed_minutes(self) -> None:
        p = pipeline([job("test", 2.1, count=2, multiplier=2)])
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 1}]))
        self.assertEqual(result["totals_before_reserve"]["consumed_minutes"], 4.2)
        self.assertEqual(result["totals_before_reserve"]["provider_billable_minutes"], 12)
        self.assertEqual(result["workloads"][0]["developer_wait_per_event_min"], 2.1)

    def test_self_hosted_compute_is_reported_and_tco_is_explicit(self) -> None:
        p = pipeline([job("test", 9, kind="self-hosted", multiplier=0)])
        p["workflows"][0]["jobs"][0]["runs_on"]["pool_id"] = "pool-a"
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 2}],
                                          self_hosted_costs={"pool-a": {"usd_per_compute_hour": 10, "monthly_fixed_cost_usd": 30}}))
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 0)
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 0)
        self.assertEqual(result["projected_after_reserve"]["consumed_minutes"], 18)
        self.assertEqual(result["self_hosted_usage"]["monthly_total_cost_usd"], 33)

    def test_self_hosted_work_is_not_added_to_the_provider_billing_cap(self) -> None:
        p = pipeline([job("hosted", 19), job("own", 2, kind="self-hosted", multiplier=0)])
        p["workflows"][0]["jobs"][1]["runs_on"]["pool_id"] = "pool-a"
        result = cost.estimate(self.model(p, [{"id": "push", "workflow": "ci", "events_per_month": 100}],
                                          self_hosted_costs={"pool-a": {"usd_per_compute_hour": 5, "monthly_fixed_cost_usd": 20}}))
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 1900)
        self.assertEqual(result["projected_after_reserve"]["consumed_minutes"], 2100)
        self.assertEqual(result["budget"]["gate"], "pass")

    def test_missing_self_hosted_tco_makes_the_complete_gate_incomplete(self) -> None:
        p = pipeline([job("own", 9, kind="self-hosted", multiplier=0)])
        result = cost.estimate(self.model(p, [{"id": "push", "workflow": "ci", "events_per_month": 2}]))
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 0)
        self.assertEqual(result["budget"]["gate"], "incomplete")

    def test_unknown_duration_and_runner_make_gate_incomplete(self) -> None:
        p = pipeline([job("test", None)])
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 1}]))
        self.assertEqual(result["budget"]["gate"], "incomplete")
        p = pipeline([job("test", 3, kind="unknown")])
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 1}]))
        self.assertEqual(result["budget"]["gate"], "incomplete")

    def test_retry_cancel_matrix_and_reserve_are_counted(self) -> None:
        p = pipeline([job("test", 10, count=4, max_parallel=2)])
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 2,
                                               "attempt_multiplier": 1.5, "cancelled_fraction": 0.2,
                                               "cancelled_runtime_fraction": 0.5, "queue_wait_min": 3}], unexpected_reserve_fraction=0.1))
        # 40 consumed per run * 2 events * (1.5 * (0.8 + 0.2 * 0.5)) = 108; plus 10% = 118.8.
        self.assertAlmostEqual(result["projected_after_reserve"]["consumed_minutes"], 118.8)
        self.assertEqual(result["workloads"][0]["developer_wait_per_event_min"], 30)

    def test_cancelled_subminute_job_is_rounded_per_job(self) -> None:
        p = pipeline([job("test", 2.1)])
        result = cost.estimate(self.model(p, [{"id": "cancelled", "workflow": "ci", "events_per_month": 3,
                                               "attempt_multiplier": 1, "cancelled_fraction": 1,
                                               "cancelled_runtime_fraction": 0.2}]))
        self.assertAlmostEqual(result["projected_after_reserve"]["consumed_minutes"], 1.26)
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 3)
        self.assertEqual(result["projected_after_reserve"]["provider_billable_minutes"], 3)

    def test_unauthorized_budget_increase_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires budget_exception_authorized"):
            cost.estimate(self.model(pipeline([job("test", 1)]), [], authorized_budget_minutes=2001))

    def test_missing_workloads_does_not_pass_as_zero(self) -> None:
        result = cost.estimate(self.model(pipeline([job("test", 1)]), []))
        self.assertEqual(result["budget"]["gate"], "incomplete")

    def test_missing_trigger_frequency_or_incomplete_inventory_blocks_gate(self) -> None:
        p = pipeline([job("test", 1)], triggers=[{"event": "pull_request"}, {"event": "schedule"}])
        result = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 10}]))
        self.assertEqual(result["budget"]["gate"], "incomplete")
        codes = [item["code"] for item in result["diagnostics"]["insufficient_information"]]
        self.assertIn("workflow_event_frequency_missing", codes)
        incomplete = cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 10}],
                                              workflow_inventory_complete=False))
        self.assertEqual(incomplete["budget"]["gate"], "incomplete")

    def test_budget_workload_cannot_omit_jobs(self) -> None:
        p = pipeline([job("tests", 2), job("security", 90)])
        with self.assertRaisesRegex(ValueError, "cannot omit jobs"):
            cost.estimate(self.model(p, [{"id": "pr", "workflow": "ci", "events_per_month": 1,
                                          "jobs": ["tests"]}]))

    def test_unknown_queue_wait_does_not_block_compute_budget_gate(self) -> None:
        p = pipeline([job("test", 2)])
        workload = {"id": "pr", "workflow": "ci", "trigger": "pull_request", "events_per_month": 1,
                    "attempt_multiplier": 1, "cancelled_fraction": 0, "cancelled_runtime_fraction": 0}
        result = cost.estimate({"pipeline": p, "workloads": [workload], "workflow_inventory_complete": True,
                                "unexpected_reserve_fraction": 0})
        self.assertEqual(result["budget"]["gate"], "pass")
        self.assertIsNone(result["totals_before_reserve"]["developer_wait_minutes"])

    def test_missing_retry_or_cancel_assumptions_fail_closed(self) -> None:
        p = pipeline([job("test", 1)])
        result = cost.estimate({"pipeline": p, "workflow_inventory_complete": True,
                                "workloads": [{"id": "pr", "workflow": "ci", "trigger": "pull_request", "events_per_month": 1}],
                                "unexpected_reserve_fraction": 0})
        self.assertEqual(result["budget"]["gate"], "incomplete")

    def test_architecture_compare_returns_delta(self) -> None:
        base = self.model(pipeline([job("test", 10)]), [{"id": "pr", "workflow": "ci", "events_per_month": 10}])
        candidate = self.model(pipeline([job("test", 5)]), [{"id": "pr", "workflow": "ci", "events_per_month": 10}])
        result = cost.compare(base, candidate)
        self.assertEqual(result["projected_delta"]["consumed_minutes"]["absolute"], -50)


class SchemaAndCliTests(unittest.TestCase):
    def test_schemas_and_json_examples_parse(self) -> None:
        for path in (ROOT / "assets/schemas").glob("*.json"):
            json.loads(path.read_text(encoding="utf-8"))
        example = json.loads((ROOT / "examples/pipeline-normalized.json").read_text(encoding="utf-8"))
        self.assertEqual(analyze.validate_pipeline(example)["provider"], "github-actions")

    def test_json_schemas_validate_fixtures_and_tool_results(self) -> None:
        try:
            from jsonschema import Draft202012Validator, ValidationError
            from referencing import Registry, Resource
        except ImportError:
            self.skipTest("install pinned tests/requirements.txt for JSON Schema contract tests")
        schemas = {}
        registry = Registry()
        for path in (ROOT / "assets/schemas").glob("*.schema.json"):
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            schemas[path.name] = schema
            registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
        pipeline_schema = Draft202012Validator(schemas["normalized-pipeline.schema.json"], registry=registry)
        budget_schema = Draft202012Validator(schemas["budget-input.schema.json"], registry=registry)
        analysis_schema = Draft202012Validator(schemas["analysis-result.schema.json"], registry=registry)
        budget_result_schema = Draft202012Validator(schemas["budget-result.schema.json"], registry=registry)
        execution_schema = Draft202012Validator(schemas["execution-comparison-input.schema.json"], registry=registry)
        pipeline_data = json.loads((ROOT / "examples/pipeline-normalized.json").read_text(encoding="utf-8"))
        case_data = json.loads((ROOT / "case-studies/olympus/fixtures/representative-pipeline.ir.json").read_text(encoding="utf-8"))
        pipeline_schema.validate(pipeline_data)
        pipeline_schema.validate(case_data)
        budget_data = json.loads((ROOT / "examples/budget-model.json").read_text(encoding="utf-8"))
        budget_schema.validate(budget_data)
        budget_within_data = json.loads((ROOT / "examples/budget-model-within-cap.json").read_text(encoding="utf-8"))
        budget_schema.validate(budget_within_data)
        unauthorized = {**budget_within_data, "authorized_budget_minutes": 2001}
        with self.assertRaises(ValidationError):
            budget_schema.validate(unauthorized)
        analysis_schema.validate(analyze.analyze(pipeline_data))
        budget_result_schema.validate(cost.estimate(budget_data))
        execution_schema.validate({"baseline": {"measurement_status": "measured", "runs": [{"id": "a", "consumed_minutes": 1, "provider_billable_minutes": 1, "developer_wait_min": 1}]},
                                   "candidate": {"measurement_status": "measured", "runs": [{"id": "b", "consumed_minutes": 1, "provider_billable_minutes": 1, "developer_wait_min": 1}]}})


class RunComparisonTests(unittest.TestCase):
    def test_comparison_separates_samples_from_monthly_projection(self) -> None:
        baseline = {"measurement_status": "measured", "runs": [
            {"id": "1", "consumed_minutes": 4, "provider_billable_minutes": 5, "developer_wait_min": 3,
             "jobs": [{"id": "test", "consumed_minutes": 3, "provider_billable_minutes": 4}]},
            {"id": "2", "consumed_minutes": 8, "provider_billable_minutes": 10, "developer_wait_min": 6}
        ]}
        candidate = {"measurement_status": "estimated", "runs": [
            {"id": "3", "consumed_minutes": 2, "provider_billable_minutes": 3, "developer_wait_min": 2}
        ]}
        result = executions.compare({"baseline": baseline, "candidate": candidate})
        self.assertEqual(result["baseline"]["sample_totals"]["consumed_minutes"], 12)
        self.assertEqual(result["baseline"]["developer_wait_percentiles_min"], {"p50": 3, "p95": 6})
        self.assertEqual(result["delta_per_run_mean"]["consumed_minutes"]["absolute"], -4)
        self.assertIn("no monthly projection", result["notes"][0])

    def test_cli_budget_failure_has_nonzero_exit_and_json(self) -> None:
        p = self.model_for_cli()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "budget.json"
            path.write_text(json.dumps(p), encoding="utf-8")
            env = {**os.environ, "PYTHONPATH": str(SCRIPTS)}
            result = subprocess.run([sys.executable, "-m", "cicd_tools", "estimate", "--input", str(path)],
                                    cwd=ROOT, env=env, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["budget"]["gate"], "fail")

    @staticmethod
    def model_for_cli() -> dict:
        return {"pipeline": pipeline([job("build", 21)]), "workflow_inventory_complete": True,
                "workloads": [{"id": "pr", "workflow": "ci", "trigger": "pull_request", "events_per_month": 100,
                                                                          "attempt_multiplier": 1, "cancelled_fraction": 0,
                                                                          "cancelled_runtime_fraction": 0, "queue_wait_min": 0}],
                "workflow_inventory_complete": True, "unexpected_reserve_fraction": 0}


if __name__ == "__main__":
    unittest.main()

