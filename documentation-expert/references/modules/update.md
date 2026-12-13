# `update` module

Bring an existing document to the final verified state. Preserve useful
structure, project vocabulary, links, and historical context while correcting
stale current claims.

## Procedure

- Find the canonical page and its owner; check whether it should be extended or
  whether another audience needs a separate guide.
- Confirm current facts from implementation, schema, accepted contract, tests,
  configuration, and relevant decisions.
- Rewrite stale claims instead of appending contradictory notes. Update
  examples, routes, commands, settings, schemas, diagrams, screenshots, and
  links touched by the change.
- Explain security boundaries, invariants, failure modes, prerequisites,
  operational order, and recovery where they affect safe use.
- Write from the final source state, not from an intermediate plan. Preserve
  intentionally historical records and mark them clearly.
- Verify claims, paths, anchors, commands, examples, rendering, and generated
  sources that changed.

Do not clean up unrelated content or duplicate a current contract. If evidence
shows the code violates a documented guarantee, report the conflict rather than
silently redefining the guarantee.
