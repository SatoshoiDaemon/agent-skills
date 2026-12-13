# API and contract testing

Verify APIs at the boundary clients actually use. A valid schema is not proof of semantic correctness: status, authorization, state transitions, persistence, event delivery, idempotency and error contracts need their own oracles.

## HTTP contract checklist

For each relevant operation, derive cases from method/path, request headers and body, auth identity, query options, pre-state and expected effects. Assert:

- Status code and stable headers, including content type, cache and location semantics where promised.
- Response schema, required and optional fields, nullability, formats, ordering and pagination semantics.
- Error category and body without leaking internals or sensitive data.
- Durable persistence, events, jobs or external calls when they are part of the contract.
- No persistence, event or external side effect when authorization or validation rejects an operation.
- Authentication/authorization for each identity, action, resource, tenant and relevant context.

Test absent and malformed fields, wrong content types, boundary values, unexpected or duplicate fields where the contract specifies behavior, nonexistent resources, expired credentials, cross-tenant IDs, retries, duplicate commands, concurrent requests, and backend failures.

## OpenAPI and JSON Schema

Validate requests/responses against the supported schema version and check compatibility between producer and consumer revisions. Treat schema validation as a structural contract only. It does not prove a price is calculated correctly, an authorization decision is safe, or a response reflects persisted state. Keep schemas aligned with runtime validation and version them with the API.

Schema-driven tools such as Schemathesis are useful for generating edge cases and detecting server errors. Constrain them to local or authorized test environments, use synthetic data, and preserve reproducible examples. Generated cases still need semantic assertions and security review.

## Pact and consumer-driven contracts

Consumer tests record the interactions that a consumer needs; provider verification replays them against a locally running provider with controlled provider states. Publish verification results and use deployment compatibility checks only when the provider versions and broker metadata correspond to the intended release policy.

Pact contracts should express minimal consumer needs, not mirror an entire response. Provider verification should exercise request extraction and validation before stubbing downstream dependencies; otherwise malformed inputs may never reach real validation. Contract tests do not replace provider unit, database, security or acceptance tests.

## Protocol edges

- **Pagination:** test empty, one page, next/previous tokens, stable ordering under inserts, invalid cursor, and tenant scoping.
- **Filtering/sorting:** test supported fields, invalid fields, tie behavior, encoding and authorization filters.
- **Rate limiting:** use a controlled clock or known quota; assert reset/window behavior and no extra side effect.
- **Idempotency:** repeat same key and payload, same key/different payload, concurrent same-key requests, and retry after partial failure.
- **Webhooks:** signature, replay window, duplicate delivery, retries, event order, timeout, and acknowledgment only after durable acceptance.
- **WebSocket/SSE:** authentication at connect and reconnect, ordering, disconnect, backpressure, expiry and cleanup.
- **Versioning:** prove older consumers remain compatible where promised; identify removals, changed defaults, enum expansion and error changes.

## Meaningful error behavior

An error response can be correct while the operation has already updated a row, charged a payment, queued a job or exposed data. Assert postconditions and side effects independently. For security-sensitive rejection, read back durable state and inspect event/audit records.
