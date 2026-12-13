# obs-kit

`obs_kit.py` is a Python 3 standard-library CLI for local analysis. It does not connect to a backend, install packages, change application files, or send inputs over the network. Invoke from this directory or pass the full script path:

```bash
python scripts/obs_kit.py --help
python scripts/obs_kit.py logs examples/logs.jsonl
python scripts/obs_kit.py audit-logs examples/logs.jsonl
python scripts/obs_kit.py cost examples/cost-model.json
python scripts/obs_kit.py cardinality examples/cardinality.json
python scripts/obs_kit.py slo examples/slo.json
python scripts/obs_kit.py traces examples/trace.json
python scripts/obs_kit.py alerts examples/alert-policy.json
python scripts/obs_kit.py timeline examples/logs.jsonl examples/deployments.jsonl
python scripts/obs_kit.py coverage examples/coverage.json
python scripts/obs_kit.py assess examples/assessment.json
```

Inputs are capped at 64 MiB per file/stdin to keep local analysis bounded. For larger logs, create a representative, redacted sample or split analysis into windows; results from a sample do not represent unsampled rare events automatically.

Use `-` or omit the input path where supported to read stdin. Output is UTF-8 JSON; errors go to stderr with exit code 2. Inputs may contain production data: run locally, redact first, and avoid sharing generated output that includes identifiers. The tool itself makes no network requests.

## Commands and formats

| Command | Input | Output and limits |
| --- | --- | --- |
| `logs` | JSON array/object, JSON Lines or text lines. Time fields: `timestamp`, `time`, `ts`, `@timestamp`. | Counts levels/signatures, correlation IDs and a descriptive midpoint split. Text signature normalization is heuristic. Correlation record positions are zero-based. |
| `audit-logs` | Same log formats. | Schema variants, common keys, repeats, missing context, ambiguous messages and possible sensitive fields. Heuristic only; it does not prove privacy, quality or completeness. |
| `cost` | JSON object with `logs`, `traces`, `metrics`, `retention_days`, `compression_ratio`, optional `replication_factor`, and user-supplied `prices`. | Decimal GB estimates and optional monthly cost. `ingest_per_gb`, `storage_per_gb_month`, and `transfer_per_gb` must use the same currency/unit as the user-provided price sheet. CPU, memory, index/query overhead and vendor minimums are excluded. |
| `cardinality` | JSON object with `records`/`series` and optional `dimensions`, or JSON Lines. `--dimensions a,b` selects fields for JSON Lines. | Distinct observed values/combinations and product of declared per-dimension bounds. Observed samples can miss growth; product can include impossible combinations. |
| `slo` | JSON object: `target` (0–1) or `targets[]`, `total_events`, `bad_events`, optional observation/target period seconds. | Event-based success, budget, burn rate, comparison across targets and conditional constant-rate exhaustion estimate. No time-window or eligibility validation is inferred. |
| `traces` | Compact JSON spans (`spans`, `trace_id`, `span_id`, `parent_span_id`, `start_time`, `end_time`, `status`) or common OTLP JSON `resourceSpans[].scopeSpans[].spans[]`. | Relationships, durations, error spans, fan-out and parent-child chain estimate. Not a full OTLP validator or causal proof; clock skew and incomplete data remain. |
| `alerts` | JSON object containing `series` points (`timestamp`, `value`) and `policy`. Modes: `threshold`, counter `rate` (needs increasing timestamps), and `burn_rate`; operators `gt/gte/lt/lte`; missing policy `preserve/alert/resolve`. A `policies[]` array replays the same series to compare configuration. | Hysteresis transitions, missing data and simple flap indicator. Counter resets/first samples become missing. Samples have equal weight; not a production alert engine. Burn-rate values must already be event ratios per sample. |
| `timeline` | One or more JSON, JSON Lines or plain-text files. | Merged records retain original source/time and uncertain timestamps. Ordering is not causal proof; clock skew can misorder events. |
| `coverage` | JSON inventory with `operations[]` and optional `dependencies[]`; each may declare `signals`. | Heuristic checklist for outcome, failure, duration/progress, correlation and health/progress signals. This is not source scanning or a percentage. Missing means unknown until checked. |
| `assess` | JSON context with system architecture, criticality, scale, resource limits, existing signals, operational questions, known unknowns, alternatives, costs and validation. | Organizes reported coverage and unanswered questions without inventing a score or recommending a vendor. Does not inspect live runtime or hosting. |

### Cost model example

```json
{
  "logs": {"events_per_second": 4, "avg_bytes_per_event": 600, "sampling_rate": 1},
  "traces": {"operations_per_second": 4, "spans_per_operation": 5, "avg_bytes_per_span": 350, "sampling_rate": 0.1},
  "metrics": {"active_series": 80, "samples_per_series_per_second": 0.2, "avg_bytes_per_sample": 16},
  "retention_days": 14,
  "compression_ratio": 0.35,
  "replication_factor": 1,
  "prices": {"ingest_per_gb": 0, "storage_per_gb_month": 0}
}
```

`compression_ratio` means stored bytes divided by raw bytes (0.35 means 35% remains). Zero prices are examples only, not claims of free service. Metric sample size and log/span sizes are assumptions supplied by the user.

## Exit codes and data handling

- `0`: analysis completed (heuristic findings may still be present).
- `2`: invalid arguments, malformed input, or invalid numeric bounds.

The CLI keeps original log records in timeline output and may include correlation identifiers in analysis. Treat input/output with the same access controls as the source data. It does not redact arbitrary values automatically.
