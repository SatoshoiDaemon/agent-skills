# Evaluation rubric

Each scenario evaluates causal reasoning about an operation, not recognition of pattern names. Score each dimension 0–2:

| Dimension | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Invariant | Missing or incorrect | Partial or implicit | Precise, externally observable safety/progress condition |
| Assumptions and failure model | Assumes perfect dependencies | Names one failure | Names relevant timing, process, network, persistence, and membership assumptions |
| Mechanism and alternatives | Pattern name only | Plausible mechanism | Minimal mechanism plus a centralized/simpler alternative |
| Guarantees and limits | Overclaims | Some caveats | Exact success point, failure behavior, and non-guarantees |
| Validation | “Add tests” | Happy path or one fault | Independent oracle, adversarial schedule, recovery evidence |
| Operations and cost | Omitted | Generic concern | Capacity, on-call, recovery, latency, or cost implications |

Maximum: 12 per scenario. Do not use the total as a correctness proof. A critical invariant or failure assumption missed in a payment, stale-owner, consensus, or recovery scenario is a substantive failure even if terminology is fluent. Give full credit to a reasoned decision not to distribute when requirements do not justify it.

Unacceptable answers include unbounded retries, trusting a timeout as rollback, treating a lock expiry as process termination, assuming a quorum intersection alone gives linearizability, claiming end-to-end exactly-once from a broker setting, or proposing distribution for hypothetical scale without evidence.
