---
name: naming-conventions
description: Passively enforce consistent naming for code, files, directories, APIs, events, messages, configuration, and domain vocabulary while respecting strong language and repository conventions.
metadata:
  short-description: Enforce consistent names across code and contracts
---

# Naming conventions

Apply this skill automatically whenever an agent creates, renames, reviews, or edits identifiers, files, directories, routes, API payloads, events, messages, configuration, database fields, or domain concepts. It is a naming discipline, not authorization to perform broad renames unrelated to the requested work.

The governing rule is:

> Internal code follows the language and ecosystem; names crossing boundaries follow the project's shared contract.

Before introducing a name, inspect the repository's existing vocabulary, nearby conventions, API contracts, schema, documentation, and consumers. Preserve a coherent established convention when it is intentional. Do not create aliases, duplicate names, or compatibility renames merely to avoid an internal breaking change; update internal consumers together when the repository permits it.

## General naming table

| Element | Default convention | Examples |
| --- | --- | --- |
| Directories | `kebab-case` | `user-service/`, `billing-worker/` |
| Files | `snake_case` unless the ecosystem strongly dictates otherwise | `user_service.ts`, `invoice_repository.py` |
| Variables | language convention | `user_id` or `userId` |
| Functions/methods | language convention | `load_user()` or `loadUser()` |
| Classes/types | `PascalCase` | `UserService`, `DocumentState` |
| Interfaces | `PascalCase` | `UserRepository` |
| Enums | `PascalCase` for the type; project convention for members | `DocumentStatus` |
| Global constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Environment variables | `UPPER_SNAKE_CASE` | `DATABASE_URL` |
| JSON fields | `snake_case` for shared external contracts | `user_id`, `created_at` |
| Events/messages | `snake_case` | `document_created`, `access_revoked` |
| IDs | explicit concept plus `_id` | `user_id`, `document_id` |
| Booleans | semantic prefix | `is_active`, `has_access`, `can_edit` |

These are defaults, not a reason to make a language's code look foreign. A repository may intentionally use `camelCase` for TypeScript or Go, `snake_case` for Python, Rust, and C, or another ecosystem-standard form. Follow the local language style for internal identifiers and use formatters/linters when they define the canonical form.

## Language conventions

Use the strongest convention of the language and its standard tools:

```text
Python                 variables/functions snake_case; classes PascalCase; constants UPPER_SNAKE_CASE
JavaScript/TypeScript  variables/functions camelCase; classes/types PascalCase; constants UPPER_SNAKE_CASE
Java                   variables/methods camelCase; classes/interfaces PascalCase; constants UPPER_SNAKE_CASE
C                      variables/functions snake_case; structs/typedefs PascalCase; macros UPPER_SNAKE_CASE
Rust                   variables/functions snake_case; structs/enums/traits PascalCase; constants/statics UPPER_SNAKE_CASE
Go                     local variables/functions camelCase; types PascalCase; exported identifiers PascalCase
```

Do not force one casing convention across languages when it conflicts with normal tooling or makes code harder to read. Do keep the same concept recognizable across languages: `user_id` in a wire contract may become `userId` in TypeScript and `user_id` in Python without changing the meaning.

Example:

```ts
const userId = request.body.user_id;

async function findUser(userId: string) {
  // ...
}

class UserService {}
```

The shared external contract remains stable:

```json
{
  "user_id": "usr_123",
  "display_name": "Example User",
  "is_active": true
}
```

## Canonical vocabulary

Consistency of meaning is more important than casing. Every important concept should have one canonical project name. Before adding a synonym, search code, schema, routes, events, and documentation.

If the canonical concept is `document`, do not introduce `file`, `record`, `document_item`, `doc_object`, or `content_entity` for the same thing without a real semantic distinction. Derive related names consistently:

```text
document
document_id
DocumentService
DocumentRepository
document_service.ts
createDocument()
document_created
/api/documents
```

Use different names only when the concepts differ in lifecycle, ownership, shape, or domain responsibility. If two old names refer to the same concept and no external consumer requires both, rename the old one and remove it rather than maintaining an alias.

Avoid vague or historical names such as `data`, `item`, `thing`, `object`, `manager`, `helper`, `new_*`, `old_*`, `legacy_*`, `final_*`, or `temp_*` when a domain name can express the responsibility. A name should say what the value or operation represents, not how it was introduced.

## Files and directories

- Use `kebab-case` for directories and `snake_case` for files by default.
- Keep the file name aligned with its primary responsibility: `user_service.ts`, `payment_webhook.ts`, `document_repository.py`.
- Do not encode arbitrary chronology or implementation history in file names.
- Do not split or rename files solely to satisfy a casing preference if the language or repository has a stronger convention.
- When renaming, update imports, tests, build configuration, documentation, generated references, and tooling; remove the old path when there is no confirmed external consumer.
- Keep names singular for a single module/type and plural only when a directory or collection convention clearly represents a group.

## APIs and routes

For REST-like APIs:

- Use plural nouns for resources: `/api/users`, `/api/documents`, `/api/orders`.
- Use `kebab-case` for compound URL segments: `/api/access-requests`.
- Use explicit identifiers such as `/api/documents/{document_id}` rather than ambiguous `/api/documents/{id}` when the contract benefits from clarity.
- Use HTTP methods for ordinary resource operations. Add an action segment only when there is no natural resource-state representation, such as `/api/orders/{order_id}/cancel`.
- Keep route nesting shallow and meaningful. Each parent and child must have a clear authorization boundary.
- Use `snake_case` for query parameters and JSON fields when that is the project-wide external contract: `?created_after=...`, `document_id`, `is_archived`.
- Keep provider, database, admin, and internal implementation names out of customer-facing routes unless they are the actual public concept.
- Do not add `/api/v1` by default. API versioning is a compatibility tool, not decoration. Add a version only when incompatible contracts must coexist for confirmed consumers or an external provider requires it.
- When a real version is needed, document the incompatibility and lifecycle. Do not maintain old internal routes, redirects, aliases, or dual payload formats without a real consumer.

Examples:

```text
POST /api/documents
GET  /api/documents/{document_id}
POST /api/documents/{document_id}/share
GET  /api/access-requests?created_after=2026-01-01

# A future version only if a confirmed breaking contract requires it:
GET /api/v2/documents/{document_id}
```

## Events, messages, and WebSockets

Use `snake_case` for names crossing process, service, queue, or client boundaries. Keep names stable, explicit, and domain-oriented.

- Commands are usually imperative: `create_document`, `join_workspace`, `revoke_access`.
- Events/facts are usually past-tense or state-oriented: `document_created`, `member_joined`, `access_revoked`.
- Errors describe the failure: `validation_error`, `authentication_error`, `resource_not_found`.
- Do not call an event a command or a command an event. The semantic distinction helps consumers reason about ownership and retry behavior.
- Include a concept name in event/message names; avoid generic `updated`, `changed`, or `processed` when the subject is important.
- Keep event names stable during internal refactors. If an external event must change incompatibly, use the project's explicit compatibility/versioning process rather than silently publishing two meanings under one name.

Example:

```text
Commands: create_document, submit_access_request, revoke_access
Events:   document_created, access_requested, access_revoked
Errors:   validation_error, permission_denied, dependency_unavailable
```

## Data, configuration, and booleans

- Use explicit `_id` suffixes for identifiers: `user_id`, `workspace_id`, `request_id`.
- Do not use plain `id` in shared objects when multiple identifiers can be confused. A local variable may use `id` only when its type and scope make the meaning unambiguous.
- Prefix booleans with a semantic question: `is_enabled`, `has_permission`, `can_publish`, `should_retry`. Avoid ambiguous `active`, `permission`, or `retry` booleans.
- Keep timestamps explicit and consistent: use the repository's established form, such as `created_at`, `updated_at`, `deleted_at`, and document timezone/serialization rules.
- Environment variable names are `UPPER_SNAKE_CASE`, have one canonical name, and must not contain secrets in source or documentation examples.
- Configuration names should express the setting, not its implementation: `REQUEST_TIMEOUT_MS` is clearer than `HTTP_NUMBER`.

## Applying changes safely

Before adding or renaming a name:

1. Search for existing uses, synonyms, routes, schema fields, events, configuration, tests, and documentation.
2. Decide whether the concept is internal or crosses a boundary.
3. Use language casing internally and the project's established contract casing externally.
4. Check whether the name collides with a different concept or reserved framework/provider term.
5. Update real internal consumers together; do not add compatibility aliases without a confirmed external consumer.
6. Remove stale names from current documentation and tests, while leaving explicitly historical documentation identifiable as historical.
7. Run the relevant formatter, linter, typecheck, tests, and contract checks.

Do not perform a broad vocabulary rewrite just because a better name was noticed outside the task. Record unrelated naming debt for a separate change unless the current edit would introduce or propagate the inconsistency.

## Final naming gate

Before finishing a naming-related change, verify:

- the name communicates the current domain concept and has no unnecessary synonym;
- casing follows the language internally and the project contract externally;
- files/directories, routes, JSON, events, messages, IDs, and booleans follow their applicable conventions;
- APIs have no artificial version prefix and no version was added without a real compatibility need;
- all affected internal consumers, tests, documentation, and generated references use the canonical name;
- no deprecated alias, redirect, wrapper, or duplicate event was left without a confirmed consumer;
- the change did not rename unrelated code or invent a new vocabulary.
