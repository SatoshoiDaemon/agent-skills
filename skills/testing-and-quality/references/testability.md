# Testability and architecture

Good testability usually follows from clear ownership and explicit behavior. Consider testability while designing production code, but do not introduce artificial abstractions whose only purpose is to mock every dependency.

## Helpful properties

- Pure domain rules separated from I/O where that clarifies logic.
- Explicit dependencies and stable public contracts.
- Ports/adapters around real external boundaries.
- Small modules with clear state ownership and lifecycle.
- Explicit state transitions and observable side effects.
- Controllable clocks and random sources.
- Deterministic schedulers or queues for async coordination.
- A repository/service interface only where it represents a meaningful port.
- Idempotent commands and inspectable event/persistence boundaries.

## Diagnose design friction

Look for global mutable state, hidden singletons, ambient time/randomness, constructors that perform network work, unbounded background tasks, mixed calculation and persistence, swallowed exceptions, non-injectable file paths, and modules with many unrelated responsibilities.

Ask what guarantee would improve if the design changed. A seam is justified when it clarifies ownership or makes failure handling explicit, not merely because a mocking library cannot reach a private method. A fake should not become a second production implementation.

Prefer targeted changes with tests around both the new boundary and the original end-to-end contract. Evaluate clarity, correctness, maintainability and runtime behavior together.
