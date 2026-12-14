# Documentation coverage: [system/domain]

**Audience and scope:** [who needs what, product/version, checked revision]

| Surface | Audience task | Importance and reason | Canonical source | Canonical doc | Gap / status | Discovery route | Smallest useful action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Payment retry contract | Integrator handles timeout safely | High: duplicate charge risk | `contracts/payments.json` | `docs/payments.md` | Partial: idempotency response missing | README → API index | Add retry semantics with tests as evidence |

## Decisions

- Adequate content intentionally left unchanged: [items and reason]
- Heuristic mappings needing verification: [items]
- Highest-impact gaps and evidence: [items]
