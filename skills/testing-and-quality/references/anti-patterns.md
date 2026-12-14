# Test anti-patterns

| Anti-pattern | Consequence | Better approach |
|---|---|---|
| Coverage chasing | Tests execute code without proving outcomes. | Trace requirements, assertions and risks; use coverage as an execution map. |
| Assertion-free test | Any behavior passes. | Assert a meaningful result, state change or required effect. |
| Tautological oracle | Expected output shares the production defect. | Use an independent contract, model, invariant or known example. |
| Overmocking | Mock setup makes the claimed behavior inevitable. | Mock only boundaries; keep policy and at least one real-dependency path active. |
| Mocking the system under test | Nothing meaningful is exercised. | Invoke the public behavior of the real target. |
| Testing implementation details/private methods | Refactors break tests while behavior remains correct. | Test public contract; extract a meaningful responsibility only when useful. |
| Snapshot abuse | Large unstable diffs hide meaningful changes; bad output can be blessed. | Use narrow snapshots and explicit semantic assertions. |
| Happy-path-only testing | Missing input, failure, boundary and authorization cases. | Derive equivalence classes, decision rules, transitions and risks. |
| Ignoring boundaries | Off-by-one, overflow, empty and maximum errors pass. | Use boundary-value analysis from the contract. |
| Ignoring negative scenarios | Fail-open or partial-write defects pass. | Assert rejection and absence of forbidden side effects. |
| Duplicate tests without distinct guarantees | Slow suite, unclear ownership and redundant maintenance. | Remove only when guarantee overlap is demonstrated; preserve distinct invariants. |
| Shared mutable fixture | Order and parallelism create flakes. | Isolate state, use unique identifiers and deterministic cleanup. |
| Test-order dependency | Single tests pass, suite varies by execution order. | Make each test independently arrange its state. |
| Arbitrary sleep | Race reproduction is timing-sensitive and slow. | Use barriers, condition-based waits and bounded safety timeouts. |
| Unbounded retries | Outage or bug becomes hidden; latency grows. | Define attempt, backoff, jitter, idempotency and terminal outcome. |
| Flake masking | Retry-passed tests appear reliable without evidence. | Track first-run failure, owner, quarantine deadline and reintegration criteria. |
| Test-only production branch | Untested behavior differs from production behavior. | Inject a clock, collaborator or configuration at an existing design boundary. |
| Excessive setup | Test intent is obscured and unrelated failures accumulate. | Use focused builders and shared setup that preserves visible preconditions. |
| Fragile selectors | UI refactor causes false alarms or selectors hit wrong content. | Prefer accessible role/name or a stable explicit test identifier. |
| Database semantic mismatch | In-memory tests pass while PostgreSQL behavior fails. | Exercise the deployed engine for SQL, RLS, isolation and migration guarantees. |
| Error response after forbidden write | Security or integrity violation is hidden by status-only checks. | Read back state and inspect events after rejection. |
| Weakened assertion to satisfy CI | A regression becomes acceptable silently. | Fix code/test/environment or change policy explicitly with evidence. |
| Unjustified coverage exclusion | Quality report hides risky code. | Document narrow technical reason and keep risk evidence visible. |
| Unrealistic performance workload | Good benchmark does not represent user traffic. | Model distribution, concurrency, data, warm-up and tails from evidence. |
| Static metrics treated as proof | Heuristics replace behavior judgment. | Use metric as a prompt for review and targeted tests. |
| Mutation score treated as guarantee | Equivalent mutants, scope and oracle limits are ignored. | Review raw mutants and combine evidence types. |
| Exhaustive combinations by default | Cost explodes without risk prioritization. | Use partitions, constraints, pairwise coverage and targeted high-order cases. |
| Test passes because mock returns expected output | SUT mapping or error behavior may be wrong. | Check public output and relevant real persistence or contract boundary. |
