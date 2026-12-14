# Database migration review

## Change

- Migration identifier and purpose:
- PostgreSQL/ORM/provider versions:
- Tables, rows, write rate, and size:
- Application versions that can overlap:

## Statement inventory

| Statement | Lock/scan/rewrite | WAL/disk/replica impact | Transaction restrictions | Progress signal |
|---|---|---|---|---|
| | | | | |

## Rollout

- Expand step:
- Compatible application deployment:
- Backfill batch key, size, rate limit, resume marker:
- Constraint/index validation:
- Contract/drop step and earliest safe time:

## Safety and recovery

- Lock/statement timeout:
- Stop condition:
- Monitoring dashboard/logs:
- Backup/PITR and forward-recovery path:
- Partial-failure inspection and rerun strategy:
- Tenant/RLS/integrity checks:

## Rehearsal and approval evidence

- Production-shaped rehearsal:
- Duration and observed locks/WAL/lag:
- Validation queries and reconciliation:
- Remaining risks and decision:
