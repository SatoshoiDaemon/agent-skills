# Database performance audit

## Scope

- Application/service:
- Database engine/version/provider:
- ORM/driver/adapter versions:
- Workload and date range:
- SLO and user-visible symptom:
- Reviewer and date:

## Executive finding

- Observed facts:
- Main bottleneck(s):
- Confidence and missing evidence:
- Recommended next action:

## Workload and topology

- Read/write mix and peak concurrency:
- API/worker instances and pool budget:
- Data volume, distribution, and growth samples:
- Primary/replica/pooler topology:
- Deployment or migration timeline:

## Evidence

| Signal | Baseline/window | Interpretation | Limitations |
|---|---|---|---|
| p50/p95/p99 latency and errors | | | |
| Query fingerprints/calls/total time | | | |
| Pool acquisition and active connections | | | |
| Lock waits/deadlocks/long transactions | | | |
| CPU/memory/I/O/temp/WAL | | | |
| Table/index sizes and maintenance | | | |

## Findings and actions

| Priority | Finding and evidence | Proposed action | Correctness/security constraints | Risk/rollback | Validation |
|---|---|---|---|---|---|
| | | | | | |

## Outcome

- Before/after metrics and exact test conditions:
- Regressions/trade-offs:
- Follow-up owner and date:
