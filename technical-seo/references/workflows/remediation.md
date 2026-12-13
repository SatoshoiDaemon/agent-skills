# Remediation workflow

Use after a specific issue has been identified. First confirm the evidence and intended behavior; audit labels can be wrong or stale.

1. Reproduce the finding from the supplied evidence or independently inspect the relevant source/output. Record affected routes and templates.
2. Separate confirmed cause from hypothesis. Ask for missing policy only when it changes the safe correction; continue independent investigation meanwhile.
3. Choose the smallest correction that fixes the observable mismatch. Preserve auth boundaries, URL contracts, redirects, content parity, framework conventions, and user-facing behavior.
4. Add or update a focused automated check when the behavior can regress and the repository's test architecture supports it. Do not add a new dependency for a check that the standard library or existing tooling covers.
5. Validate the output at the same layer where the issue occurred: source/config, built HTML, HTTP response, rendered DOM, field data, or search-engine report. Run relevant existing project checks.
6. Recheck affected sibling templates and contradictory signals. For example, a canonical fix should agree with redirects, internal links, sitemap entries, and locale annotations.
7. Report the original evidence, changed files, resulting behavior, test/validation output, remaining uncertainty, and a clear rollback point if the change is deployment-sensitive.

Do not hide an error URL behind a homepage redirect, suppress a required crawler, remove access controls, or change a migration's destination merely to silence an audit warning.
