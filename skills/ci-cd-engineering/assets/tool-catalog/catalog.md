# Tool catalog

Local Python tools live in [`scripts/cicd_tools`](../../scripts/cicd_tools/). Inputs are user-controlled files; the tools do not upload data or run workflow commands.

| Tool | Use | Input/output | Known limits |
| --- | --- | --- | --- |
| `parse` | Parse GitHub Actions workflow YAML into versioned provider-neutral IR | YAML file/directory → normalized pipeline JSON | GitHub Actions only; uses safe PyYAML; expressions, remote called workflows, org policies, duration, and runtime semantics are not evaluated. |
| `validate` | Reject unsupported or malformed normalized pipeline data | Normalized JSON → validity JSON | Runtime schema checks cover the fields used by tools; the JSON Schema files are the external contracts. |
| `analyze` | Build job DAGs, find cycles/missing `needs`, estimate critical path and classify static findings | Pipeline JSON → analysis result | Durations are unknown unless added by the user; static overlap and duplicate work are heuristics. |
| `audit` | Apply structural, security, cache, artifact, and trigger checks | Pipeline JSON or parsed YAML → findings; optional nonzero on findings | Does not inspect provider settings, secrets, trusted branch rules, runner host configuration, or action code. |
| `estimate` | Enforce monthly 2,000-minute cap with monthly scenarios and uncertainty | Budget JSON → minutes, costs when supplied, gate; exit `0` pass, `1` over cap, `2` incomplete/input error | User supplies frequencies, durations and rates. Hosted per-job billing rounds to 1 minute by default; verify actual provider plan. |
| `compare` | Compare candidate architecture workload totals | Two budget JSON models → delta JSON | Reports estimates/simulations, not historical measurement. |
| `compare-runs` | Compare execution samples from run-history exports | Two run sets with declared evidence status → totals, per-run means, p50/p95 developer wait and deltas | Describes supplied samples only; it does not extrapolate monthly volume or establish causality. |
| `affected` | Map changed paths to components through a declared glob mapping | Changed path list + component map → component set | Not a build-system dependency resolver; shared/generated dependencies must be mapped explicitly. |

The result schema carries four separate classes: confirmed violations, potential risks, heuristic suggestions, and insufficient information. Do not promote a heuristic to a violation without evidence.
