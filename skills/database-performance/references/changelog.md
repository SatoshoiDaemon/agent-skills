# Changelog and maintenance notes

## 2026-12-13 — Initial release

- Created an independent Agent Skills package with a concise entry point and focused references.
- Captured the upstream snapshot: PostgreSQL 19 current and newly released; Prisma 7 stable/supported; Prisma 8 release candidate; Prisma 6 unsupported.
- Added 18 operational workflows, ten decision-quality evaluation scenarios, three review/report templates, and seven read-only PostgreSQL diagnostic scripts.
- Reviewed PostgreSQL 19 migration/release notes and Prisma 7 adapter/upgrade guidance. Release-sensitive recommendations remain version-gated.
- Clarified Prisma 7 index-schema support from its versioned feature matrix: partial indexes remain Preview; PostgreSQL INCLUDE/expression indexes and concurrent index creation need customized SQL/migration handling.
- Executed all seven SQL scripts against PostgreSQL 15.20 and PostgreSQL 19.0 (PGlite WASM); exercised pg_stat_statements both absent and present on PostgreSQL 15. A first PostgreSQL 19 run exposed version-specific vacuum progress columns; the script was narrowed to common fields and the full suite passed again.
- Checked all 33 supplied external URLs and scanned 58 unique external Markdown links. No dead link was found; the MySQL manual returned HTTP 403 to the local checker but opened in the official-docs browser. Prisma GitHub links redirected to the canonical repository.

## Maintenance triggers

Recheck this skill when PostgreSQL or Prisma releases a new major/minor affecting query plans, statistics views, adapter defaults, TypedSQL, relation loading, schema representation, or migrations; when Agent Skills changes its required frontmatter; and when a bundled SQL script is tested against another supported PostgreSQL major.

When updating, record the date, exact versions, links, changed advice, SQL compatibility results, and any deprecation/removal. Do not silently overwrite a version-sensitive recommendation. PostgreSQL 16–18 were not individually run in this initial validation.
