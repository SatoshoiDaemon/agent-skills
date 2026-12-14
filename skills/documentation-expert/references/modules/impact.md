# `impact` module

Identify documentation that may need review when implementation changes. This
module is manual: ordinary code changes do not automatically invoke it.

Inspect the requested Git diff or explicit changed-file list. Trace changed
files and symbols to routes, models, schemas, environment variables, commands,
dependencies, events, public interfaces, operational workflows, and accepted
decisions. Search for canonical docs, evidence-map links, generator inputs,
package ownership, and vocabulary aliases.

Return three groups:

- **Confirmed relationships:** explicit source-to-document links, such as an
  evidence/ownership manifest or generated reference source mapping. State what
  is confirmed; do not imply a prose edit is automatically required.
- **Possible impacts:** same-domain, symbol, path, or term matches that still
  need investigation. Label heuristic matches as heuristic.
- **Reviewed and not affected:** documents checked within the requested scope
  where no meaningful relationship was found. State the checked boundary.

Decide whether each candidate needs an edit, a manual review, a regeneration,
or no change. Recheck relevant evidence when code changes during the audit. Do
not make a single lexical match proof of semantic impact.
