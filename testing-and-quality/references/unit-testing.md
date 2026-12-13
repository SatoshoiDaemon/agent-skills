# Unit testing

Use unit tests for focused behavior that can be explained by a small contract. A unit can be a pure function, value object, entity, domain service, validator, parser, serializer, calculation, state machine or narrow component. The term does not prescribe one class or a mocking style.

## Design cases

- Express inputs as equivalence classes and boundaries.
- Cover valid and invalid states, domain errors and precedence rules.
- Assert invariants after operations and use sequences for stateful entities.
- For mathematical logic, test properties such as conservation, monotonicity, ordering or round-trip relations as well as concrete examples.
- Control collaborators only at meaningful boundaries and assert effects when they form part of the unit contract.
- For errors, assert the documented error category and that no partial mutation occurred.

Example: a money value object can test allowed scale, currency mismatch, rounding policy, zero and negative-value rules, and addition/conservation. Expected rounding should come from the domain's currency policy, not from the same production helper.

## Design pressure

Explicit dependencies and deterministic inputs make units easier to exercise. Separate business decisions from I/O when the separation clarifies ownership, but do not add interfaces, factories or production-only hooks solely to satisfy a mocking framework. A small sociable unit that uses real in-process collaborators can be simpler and more faithful than isolating every class.

Avoid directly testing private methods when public behavior provides an adequate oracle. A private helper can change without changing the contract. If its logic is unusually complex, extract it only when the new abstraction has a meaningful name and responsibility, then test that public responsibility.

## What a unit suite misses

Unit tests do not prove framework wiring, SQL semantics, database constraints, serialization across versions, browser behavior, time-zone configuration or live service compatibility. Route those guarantees to focused integration, contract or end-to-end tests rather than forcing a unit suite to simulate the entire platform.
