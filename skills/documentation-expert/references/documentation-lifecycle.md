# Documentation lifecycle

Use this reference for change impact, ownership, content generation, versioning,
and retirement. Treat documentation as a maintained product surface with a
lifecycle tied to code, contracts, releases, and operators.

## Lifecycle states

A useful lightweight lifecycle is:

1. **Proposed:** scope, audience, source, owner, and review route are known.
2. **Current:** the document is discoverable, validated against its authority,
   and maintained by an owner.
3. **Versioned or deprecated:** compatibility scope and successor are explicit;
   consumers have a migration path when needed.
4. **Historical or retired:** no longer presented as current; retained only for
   an identified audit, migration, incident, or historical need.

Do not add a workflow status to every small page if version control already
supplies sufficient history. Use explicit lifecycle metadata where consumers
could confuse versions or where retirement has material consequences.

## Ownership and review triggers

Assign ownership based on the team that can verify the claim and respond when
it changes. Good review triggers include:

- public API, event, plugin, SDK, CLI, or schema contract changes;
- config keys, defaults, secret ownership, permissions, or deployment topology;
- database model, invariant, migration, retention, or restore changes;
- command or dependency changes that affect install, build, release, or support;
- security, incident, recovery, or payment workflow changes;
- deprecation, version sunset, product ownership, or source-generator changes.

Avoid arbitrary expiration dates that no owner can satisfy. A date is useful
when knowledge becomes stale predictably (for example a temporary migration
window) or a review obligation has a clear owner.

## Change impact

When code or contracts change, inspect the diff and identify modified files,
symbols, routes, models, environment variables, commands, dependencies, events,
public interfaces, and accepted decisions. Use repository links, explicit
evidence maps, code search, package ownership, and history to find candidate
docs. Report:

- confirmed source-to-document relationships (for example a manifest explicitly
  maps a schema to its generated reference);
- possible impacts from domain, symbol, or vocabulary overlap;
- documents reviewed and found unaffected within the checked scope.

“Confirmed” means the relationship is verified, not that a prose edit is
necessarily needed. Keep possible impact heuristic and inspect it manually.
Recheck evidence if implementation changes during the investigation.

## Versioning and migration

Scope a page to a product or API version when behavior differs. Preserve old
reference material only when consumers can still use it or history has real
value. Mark it as archived/deprecated and link to the replacement. A migration
guide should identify source and target versions, compatibility window,
preconditions, ordered actions, data effects, verification, rollback or forward
recovery, and removal criteria. Do not make a historic guide look current.

## Generated/manual boundary

Track the editable source, generator, version/options, and output destination.
Regenerate through the declared build; do not patch generated output manually.
If generated output needs explanatory narrative, keep that in an adjacent
hand-authored guide or supported extension. Validate reproducibility and
review generated diffs for noisy, missing, or breaking changes.

## Maintenance cadence

Use event-driven review first: tie checks to code/contracts/releases. Add
periodic review only where the risk or external policy justifies a calendar
cadence. Retire documents that duplicate current truth with no distinct
consumer. Preserve decision and incident records as historical, not as current
instruction. Keep a minimal content map and ownership metadata where they help
maintainers find the next owner.

See [impact](documentation-drift.md), [generation](generated-documentation.md),
and [information architecture](information-architecture.md) for specialized
procedures.
