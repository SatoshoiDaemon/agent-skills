# Local tools

The toolkit is local, read-only, emits structured JSON, and makes no network calls. It uses Python 3.10+ and the standard library. Install the one pinned YAML dependency only for parsing GitHub Actions files:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt
```

Commands run from this directory with `PYTHONPATH=scripts` or from the skill root with:

```bash
PYTHONPATH=scripts python -m cicd_tools --help
```

Every successful command writes one JSON document to standard output. Input errors write a structured error to standard output and exit `2`. The tools do not edit pipeline files.

For the contract-validation tests, install the pinned test-only dependency with `python -m pip install -r tests/requirements.txt`. It is not needed by the runtime CLI.

## Commands

| Command | Input | Output and exit behavior |
| --- | --- | --- |
| `parse PATH` | One GitHub Actions YAML file or a directory of `.yml`/`.yaml` files | Normalized pipeline JSON, adapter version 1.0. Safe YAML load rejects duplicate keys and does not execute tags. |
| `validate --input pipeline.json` | Normalized pipeline | Contract validation. No other provider adapter is implemented. |
| `analyze --input pipeline.json` | Normalized pipeline | Job dependency graph, missing edges, cycles, critical path lower bound, triggers, cache, action pinning, permissions, artifacts, and classified diagnostics. |
| `audit --input PATH --github-actions` | GitHub Actions YAML path | Parse and analyze. Add `--fail-on-findings` to return 1 for confirmed violations or potential risks. |
| `estimate --input budget-model.json` | Budget model with complete pipeline inventory and workload frequencies | Monthly consumed, provider-billable, and developer-wait minutes; uncertainty and costs. Exit `0` when complete and within the cap, `1` when over cap, `2` when incomplete or malformed. |
| `compare --input compare.json` | `baseline` and `candidate` budget models | Relative and absolute deltas after reserve. |
| `compare-runs --input runs.json` | Two supplied execution samples labeled measured/estimated/simulated | Per-run and aggregate deltas plus wait p50/p95; no monthly projection. |
| `affected --input affected.json` | Changed paths and an explicit component glob map | Matched components and unmatched paths. It is a declared map, not dependency inference. |

Examples: `PYTHONPATH=scripts python -m cicd_tools parse tests/fixtures/valid/simple.yml`; `PYTHONPATH=scripts python -m cicd_tools estimate --input examples/budget-model-within-cap.json` is designed to pass; `examples/budget-model.json` intentionally exceeds the strict cap and should exit `1`.

## Normalized pipeline contract

See [normalized-pipeline.schema.json](../assets/schemas/normalized-pipeline.schema.json), [budget-input.schema.json](../assets/schemas/budget-input.schema.json), and [analysis-result.schema.json](../assets/schemas/analysis-result.schema.json). The supported adapter is `github-actions` only. Add another provider by writing an adapter that emits the same IR and tests its semantics; do not label an unimplemented provider as supported.

The YAML adapter deliberately does not estimate durations from source. Enrich each job's `duration_min` from run history or a clearly labeled estimate before using the budget gate. Supply monthly event frequency for pull requests, pushes, deployments, scheduled audits, retries, and other real workload classes. A missing duration or matrix size makes the gate `incomplete` and nonzero. Static analysis cannot determine protected-environment reviewer settings, organization policy, external reusable workflow contents, or dynamic test selection.

## Budget model semantics

- Default authorized budget is a strict **2,000 monthly minutes**. A larger value requires `budget_exception_authorized: true`; this field records explicit authorization and must not be set by an agent on its own.
- Default unexpected-run reserve is 10%. The report shows base and reserved projections.
- `consumed_minutes` estimates actual concurrent compute duration. Matrix copies multiply resource use; `max_parallel` affects wall time, not total work.
- `provider_billable_minutes` applies the per-job rounding quantum (1 minute by default for this GitHub Actions estimate) and the configured runner multiplier. Self-hosted GitHub runner minutes have provider multiplier zero.
- The hard 2,000-minute gate compares `provider_billable_minutes` only. Self-hosted compute remains visible in `consumed_minutes` and per-pool totals and requires explicit per-pool compute and maintenance costs for a complete estimate. Unknown self-hosted costs never become zero.
- `developer_wait_per_event_min` is the job critical path plus supplied queue wait. It is neither compute consumption nor provider billing.
- Hosted currency rates are optional inputs and missing rates stay `null`, never zero. If a workload uses self-hosted runners, `self_hosted_costs` per pool must include `usd_per_compute_hour` and an explicitly supplied `monthly_fixed_cost_usd` (zero is valid only when entered) or maintenance labor hours/rate; otherwise the overall gate is incomplete.
- Each workload must explicitly provide `attempt_multiplier` (expected total attempts divided by first attempts), `cancelled_fraction` (share of attempts that are cancelled), and `cancelled_runtime_fraction` (average fraction of each job's duration consumed before cancellation). Missing assumptions make the gate incomplete; zero is valid only when explicitly supported or modeled as an estimate. Canceled hosted jobs are billed after per-job rounding of their partial runtime. Avoid counting the same retry or cancellation twice.
- `queue_wait_min` is optional. When absent, the budget calculation can still pass, but developer-perceived time is `null` and the report flags insufficient information. Supply average queue/provisioning/retry wait per event when comparing feedback time.
- Set `workflow_inventory_complete: true` only after including every workflow and external caller in scope. Workloads must enumerate each declared trigger event, including scheduled audits and manual deployments; each workload row includes the full workflow job DAG so security or long-running jobs cannot be omitted. The tool cannot infer historical frequency or overlapping events from workflow syntax. Use separate workload rows for PR, commit, release, scheduled security audit, and maintenance where they differ.

Rounding, plan rates, OS/resource-class multipliers, and hosted runner images change. The adapter assumes only standard `ubuntu-*` Linux (1x), `windows-*` (2x), and `macos-*` (10x) labels when the multiplier is omitted; large, ARM, or unfamiliar runner classes require an explicit current multiplier or the gate is incomplete. Verify the configured quantum and multipliers against the exact provider plan and billing method. Estimates are not invoices.

## Finding classes

- `confirmed_violation`: statically verifiable invalid structure or over-budget projection.
- `potential_risk`: a condition worth review; static context may not establish exploitation or policy violation.
- `heuristic_suggestion`: a candidate for measurement; it may be intentional for environment, purpose, security, or isolation.
- `insufficient_information`: required semantics or measurements are unavailable. A budget gate with unknown workload cost cannot pass.

The CLI makes no claim that a YAML observation proves real runtime behavior. Always review the finding context and source workflow.
