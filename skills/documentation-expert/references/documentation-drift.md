# Documentation drift and impact analysis

Use this reference to look for stale claims and to identify docs affected by a
change. Drift is a difference in meaning or scope, not merely different text.

## Separate drift from impact

- **Drift audit:** compares an existing claim against a current source and may
  confirm a divergence.
- **Impact analysis:** names docs to inspect after a source change. It predicts
  candidates and does not prove that they are stale.
- **Textual signal:** matching names, paths, route strings, versions, or config
  keys. This is a search lead, not semantic evidence.

Never label a line as semantically stale based only on string search. A renamed
implementation symbol may preserve the public contract; a matching config key
may have changed its default or effect.

## Impact procedure

1. Pin base and target revision or capture changed files.
2. Extract changed symbols/contracts where feasible: routes, public exports,
   schemas, models, config, CLI commands, dependencies, events, and
   infrastructure definitions.
3. Find explicit source-to-doc mappings, inbound code references, docs-as-code
   metadata, generator inputs, ownership, and domain indexes.
4. Search likely terms and historical names, then inspect candidates.
5. Return confirmed relationships, possible matches, and checked documents
   found not affected; state the search boundary and revision.
6. Regenerate generated outputs from source; update authored docs when meaning
   or navigation changed; record why other candidates need no change.

Reinspect relevant evidence if code changes during the task. Avoid requiring a
doc edit for every diff; a code change may be internal, and docs may already
describe the resulting behavior accurately.

## Drift signals

Common useful signals include route paths and methods; environment keys and
defaults; command names and flags; model/table/schema names; package versions;
config property names; public symbols; event names; deployment units; and
changed decision references. Stronger signals include direct links, generated
source declarations, contract tests, and explicit ownership manifests.

## Local analyzer limits

The bundled drift and impact commands use documented patterns and explicit JSON
maps. Their reports distinguish explicit relationships from heuristic text or
path matches. They do not understand all languages, aliases, semantic version
compatibility, runtime behavior, or consumer intent. See
[`scripts/README.md`](../scripts/README.md) and verify important findings against
actual code/contracts.
