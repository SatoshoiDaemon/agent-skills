# API, event, library, SDK, and CLI documentation

## HTTP APIs

**Use when:** external or internal consumers need a stable request/response,
error, authentication, or compatibility contract.

**Suggested structure:** authority/version and base URL; authentication and
authorization boundaries; resource/operation index; parameters and validation;
request/response schemas; success and error status; pagination/rate/limits;
idempotency/retry semantics; compatibility/deprecation; runnable safe example;
link to detailed workflow guides.

**Example (illustrative, not a real API):**

```text
POST /accounts
Authentication: Bearer token with accounts:create
Request: { "display_name": "Example" }
Success: 201 with { "id": "acct_example", "status": "pending" }
Idempotency: required for caller retries using the same key
```

**Quality:** match reachable routes and serializers; include auth, validation,
defaults, errors, pagination and security-relevant guarantees; identify the
contract owner and version; link generated reference to its OpenAPI source.
**Avoid:** documenting handler internals as public contract, fake endpoints,
incomplete happy-path-only examples, or using an OpenAPI file whose semantics
are not enforced by the implementation. **Validate:** schema validation, route
and contract tests, sample request/response checks, links, and version-aware
compatibility review. The local coverage tool parses JSON OpenAPI only.

## Events and protocols

**Use when:** producers and consumers exchange asynchronous messages, streams,
frames, callbacks, or protocol operations.

**Suggested structure:** transport and channel/topic; producer/consumer role;
message name and payload schema; headers/metadata; ordering and delivery
guarantees; acknowledgement, retry, deduplication, expiration, and dead-letter
behavior; compatibility; security and ownership; example envelope.

**Example (illustrative):**

```json
{
  "type": "account.provisioned",
  "event_id": "evt_example",
  "occurred_at": "2026-01-01T00:00:00Z",
  "data": { "account_id": "acct_example" }
}
```

**Quality:** state what protocol/spec does and does not encode, distinguish
schema validity from delivery guarantees, document duplicate/out-of-order
handling and security boundaries, and identify owning producers/consumers.
**Avoid:** assuming a schema proves ordering, exactly-once delivery, consumer
behavior, or retry policy. **Validate:** AsyncAPI/schema validation, producer
and consumer contract tests, event fixture checks, compatibility tests, and
cross-reference checks. Tool support for structured surfaces must be declared
for the exact supported format/version.

## Libraries and SDKs

**Use when:** developers import a package or client and need to install,
initialize, call public APIs, handle errors, and upgrade safely.

**Suggested structure:** package purpose and supported runtime; installation;
first working example; initialization and configuration; public API reference;
authentication/lifecycle; errors and retry behavior; compatibility/support;
upgrade/deprecation guidance; source and generated-doc command.

**Example:** a client guide shows `client = Client(token=...)`, one safe
`client.accounts.get("acct_example")` call, the returned type, and how to close
the client. Replace placeholders and method names with the actual SDK contract.

**Quality:** examples compile against a supported version; distinguish
language-specific SDK behavior from server contract; state resource cleanup,
thread-safety, retries, and error types where relevant; expose documented public
symbols and extension points. **Avoid:** repeating type signatures that the
generated reference already renders, promising source-compatible behavior
without tests, or documenting private methods. **Validate:** build/typecheck
examples, doc tests, package exports, generated API diff, supported runtime
matrix, and one representative consumer workflow.

## Command-line interfaces

**Use when:** a CLI is an important user or operator surface.

**Suggested structure:** installation/version; global syntax; commands grouped
by task; flags with types/defaults/environment overrides; config and precedence;
examples; exit codes and error behavior; effect and scope; safe/production
distinctions; completion/help links.

**Example:** `tool export --format json --output ./tmp/export.json` should state
the input scope, whether it reads or writes, prerequisites, and how the caller
checks the output. The syntax is illustrative.

**Quality:** names, flags, defaults, output formats, exit codes and side effects
match the parser; all examples state working directory and target; destructive
commands make scope explicit. **Avoid:** treating `--help` as full workflow
documentation, omitting environment/config precedence, or showing a production
mutation as a casual quickstart. **Validate:** compare against generated CLI
help, run safe local commands, test documented flags, verify exit status and
sample output. Never execute destructive or costly examples merely to test
documentation.
