# Shared verification gate

Apply the relevant checks before closing a documentation task. Skip checks that
do not apply and state material exclusions; do not report them as passed.

1. **Evidence:** Changed factual claims map to code, schema, configuration,
   tests, current contracts, accepted decisions, or explicitly labeled
   hypotheses/history.
2. **References:** Links, paths, anchors, images, commands, routes, environment
   names, symbols, and examples are current for the stated revision and target
   renderer.
3. **Canonical home:** The document is in a discoverable project-appropriate
   location with a clear owner and one canonical source for current claims.
4. **Operations:** Current runbooks and operational docs do not point to removed
   routes, unsupported commands, obsolete configuration, or dead contracts.
5. **Audience:** Readers have prerequisites, permissions, inputs, expected
   outcomes, failure handling, and a safe way to verify success where relevant.
6. **Risk:** Security, privacy, data loss, migration ordering, rollback or
   forward recovery, cost, and production impact are visible when they affect
   the procedure.
7. **README:** When changed, the README is accurate for a new project reader and
   links to deeper canonical documentation.
8. **Decisions:** Significant choices have one useful record; trivial choices
   are not duplicated as ADRs; superseded records remain clearly historical.
9. **Rendering and checks:** Markdown formatting, terminology, spelling,
   navigation, generated sources, and relevant tests/linters are checked when
   available and useful. Report exactly which checks ran and their results.

If implementation, contract, tests, or documentation remain in conflict, report
the exact claims and evidence needed to resolve them. Do not silently choose the
easiest version to write.
