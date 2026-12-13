# `decisions` module: the only passive module

While the skill is explicitly active, notice and record decisions that
materially affect architecture, domain boundaries, public contracts,
schema/migrations, security, integrations, operations, dependencies, or
user-visible behavior. This is the sole passive behavior. Do not make another
module passive or activate the skill for ordinary code edits.

Before writing, search for an ADR, architecture document, decision log, or
relevant section. Extend the canonical record when it owns the topic. When no
convention exists, follow the project structure; a focused path such as
`docs/decisions/001-provider-confirmed-payments.md` is only an example.

Record a significant decision with title, status (`proposed`, `accepted`,
`superseded`, `rejected`), date/scope, context and constraints, decision,
explicit non-goals, considered alternatives and reasons, consequences/risks,
operational implications, affected domains/contracts/data/security/consumers,
and links to implementation, tests, migrations, and related decisions.

Capture the agreed decision and rationale, not every intermediate idea. Keep
trivial naming, local refactoring, and obvious implementation detail out of the
decision log. When a decision changes, preserve the old record and mark it
superseded with a link to the replacement. Continue the passive behavior only
for the duration of this explicitly activated session.
