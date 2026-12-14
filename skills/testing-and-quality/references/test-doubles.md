# Test doubles and dependency isolation

Use a double to make a boundary controllable, fast, deterministic or observable. It substitutes for a dependency; it must not decide the behavior that the test claims to verify.

## Types

| Double | Role | Example |
|---|---|---|
| Dummy | Satisfies an unused parameter | An unused context value |
| Stub | Supplies a controlled response | Clock returns a fixed instant; gateway returns a known timeout |
| Fake | Simplified working implementation | In-memory repository with uniqueness behavior for unit-level policy tests |
| Spy | Records interactions while possibly delegating | Captures an emitted command or audit event |
| Mock | Has programmed expectations that determine pass/fail on calls | Verifies a required outbound request and stable idempotency key |
| Harness | Controls lifecycle, dependencies and observation around the system | Local HTTP server, container environment, browser fixture, deterministic scheduler |

Frameworks use terms inconsistently. Explain what the object does instead of relying on its label.

## Choosing a boundary

Good candidates include email, payment gateways, clocks, randomness, remote HTTP, message transports and expensive services where the policy under test is local. Prefer dependency injection or ports/adapters when the seam is already part of the design. A local fake is appropriate only when its behavior is intentionally narrow and does not pretend to validate the real service.

Use the real dependency when behavior depends on database isolation, constraints, SQL translation, filesystem permissions, browser semantics, broker delivery, transaction rollback or protocol negotiation. A matching contract or emulator may reduce risk but is not identical evidence.

## Warning signs

- Mocking every collaborator makes the result inevitable.
- The test asserts interactions with private methods instead of a required effect.
- A mock returns data the real dependency cannot return.
- A mock model drifts from provider error, pagination, nullability, retry or timeout behavior.
- The system under test is replaced or bypassed by the mock setup.
- A fake claims to model concurrency or SQL behavior it does not implement.
- Network interception returns the expected happy response but never checks durable state or user-visible result.

Maintain contract tests for mocks and fakes when practical: execute shared examples against the real adapter and the substitute. Keep separate integration tests for guarantees that only the real dependency can establish.

## Deterministic controls

Prefer injected clocks and seeded random generators. Restore fake timers and global stubs in cleanup. Scope HTTP interceptors to a test and fail on unexpected outbound calls. Avoid leaking environment variables, process state, database rows, cookies and filesystem fixtures across tests.
