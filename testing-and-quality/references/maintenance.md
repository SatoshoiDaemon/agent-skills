# Skill maintenance procedure

Review this skill at least when its guidance is used for a version-sensitive implementation, and periodically if maintained as a shared resource. Keep changes evidence-based and focused.

## Review triggers

- New major releases or deprecations in Node.js, TypeScript, Vitest/Jest, Testing Library, Playwright, StrykerJS, fast-check, Prisma, PostgreSQL, Testcontainers, Pact, Schemathesis or k6.
- Coverage or mutation report schema changes.
- OWASP WSTG/ASVS releases or changed requirement identifiers.
- New test-design guidance with primary research or a documented production failure.
- Changes in Agent Skills specification or host conventions.
- A failing script fixture, security issue, or observed behavioral evaluation failure.

## Update steps

1. Identify the guidance affected and its source claim.
2. Consult official documentation, versioned standards, release notes or repository schemas. Prefer primary sources.
3. Record date, exact version, URL, inspected scope, limitations and migration differences in sources.md.
4. Reconcile competing or version-specific guidance. Label specification-backed facts, recommendations, context-dependent practices and hypotheses.
5. Update only relevant reference/workflow/script sections. Do not bulk-copy upstream documentation.
6. Add positive, negative and malformed-input fixtures for script changes. Run all script tests and the skill validator.
7. Review links, progressive disclosure, examples, and source references. Distinguish structural validation from behavioral evaluation.
8. Add a dated changelog entry with actual checks and unresolved caveats.

Do not silently rewrite the version snapshot. If a page's exact version cannot be determined, record it as unversioned and avoid claims that depend on a specific API.
