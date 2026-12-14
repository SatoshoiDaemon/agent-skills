# `verify` module

Validate new or existing documentation against its declared scope. Select checks
based on the content; do not run every possible check for a one-line change.
Use the [shared verification gate](../verification-gate.md) for the completion
criteria that span modules.

Check relevant:

- relative links, anchors, image paths, code references, and moved paths;
- commands, working directory, prerequisites, versions, expected outcomes, and
  side effects;
- snippets, schemas, API/event contracts, configuration names, and generated
  references;
- factual claims, invariants, examples, terminology, status, and version scope;
- Markdown formatting, heading navigation, renderer-specific syntax, and
  audience suitability.

Separate checks that passed, failed, were skipped, or cannot be verified.
Report tool/version, command, and revision for material execution results.
Static validation cannot prove semantic correctness. Do not automatically run
examples with external effects, destructive actions, costs, secrets, or
production targets. Use [`doc_tool.py`](../../scripts/README.md) where its
format and limitations fit.
