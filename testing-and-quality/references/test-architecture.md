# Test architecture and portfolio selection

Test labels are overloaded. Describe what a test exercises, which dependencies are real, what boundary it crosses, and what guarantee it offers. Choose scope from the guarantee; do not choose it because a team mandates one universal pyramid.

## Test categories and guarantees

| Category | Typical guarantee | Does not establish by itself |
|---|---|---|
| Unit / sociable unit | A focused rule or small collaboration obeys its behavior contract | Database engine semantics, routing, deployment or full user journey |
| Component | A component plus selected collaborators works across its public boundary | Compatibility with every live external service |
| Integration | Two or more real or contract-faithful parts interoperate, such as app plus PostgreSQL | Full production topology or all user outcomes |
| Contract | Consumer/provider messages conform to agreed interactions | Full system correctness, undocumented behavior or every provider state |
| Acceptance | A user or business requirement is met at an appropriate boundary | Exhaustive technical edge cases |
| End-to-end / system | A real deployment-like path connects major components | Easy fault localization, exhaustive behavior, or deterministic third-party availability |
| Smoke / sanity | A small set of critical operations works in a target environment | Broad regression safety |
| Regression | Previously fixed or protected behavior remains correct | Quality outside the selected regression inventory |
| Architecture | Dependency direction, module rules or structural constraints remain valid | Runtime business outcomes |
| Exploratory | A human explores uncertain behavior and records observations | Repeatable exhaustive automation without a reproducible artifact |

Testing trophy, pyramid, honeycomb and other shapes are portfolio metaphors. The useful questions are: what is the cost and feedback time at each scope; how faithful is the dependency; how easy is failure diagnosis; and which risks have no other evidence? The Practical Test Pyramid is one heuristic, not a target count. A frontend-heavy system may place more weight on component tests; a persistence-heavy system may need a deliberate integration portfolio.

## Allocate without waste

1. Put dense combinatorial logic in fast tests with independent oracles.
2. Put serialization, database mappings, constraints, routing, middleware and external protocol behavior at the narrowest real integration boundary.
3. Put cross-service compatibility in contracts when the contract captures consumer needs and provider verification is run.
4. Keep a small, high-value set of end-to-end journeys for critical user outcomes, permissions and deployment wiring.
5. Avoid restating the exact same example at every level unless each level contributes a distinct guarantee, such as unit policy, PostgreSQL RLS, and a real tenant journey.
6. Retain intentional overlap for critical invariants when independent paths materially reduce risk.

Compare tests by confidence, fidelity, isolation, stability, diagnosis, maintenance and execution cost. A fast test with a mock is valuable for policy behavior; it cannot prove what the real database does.
