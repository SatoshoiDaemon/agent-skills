# Sources, versions, and verification

**Checked:** 2026-12-13 (America/Sao_Paulo). Links below are upstream documentation or project repositories unless identified as complementary guidance. Versioned documentation was opened directly where noted. “Current” URLs are moving targets; recheck the target engine, extension, adapter, and hosting-service versions before applying version-sensitive advice.

## Version snapshot

| Project | Status at verification | Operational consequence |
|---|---|---|
| PostgreSQL | PostgreSQL 19.0 released 2026-11-19. The official current docs identify 19 as current and 15–19 as supported; the 2026-11-12 patch release was 18.7, 17.12, 16.16, 15.20 and 14.25. PostgreSQL 14 had reached end of support. | Treat PG19 as newly released; read 19 release/migration notes and confirm managed-service availability before depending on new features. Statistics views and settings differ by major. |
| Prisma ORM | Prisma 7 is the stable, maintained line. Official release-status docs list Prisma 8 as a release candidate and say RC-to-RC compatibility is not promised. Prisma 6 support ended 2026-11-19. | Prefer version-pinned Prisma 7 docs for stable production guidance; use Prisma 8 docs only with its RC caveat. Do not call Prisma 6 supported. |
| PostgreSQL instrumentation | pg_stat_statements is a separately installed/preloaded extension; managed services may restrict it. pg_stat_io is not available on every supported PostgreSQL major. | Detect optional views/columns and permissions before querying; use guarded or version-specific procedures. |

The PostgreSQL 19 release notes include a new REPACK command (with a CONCURRENTLY mode) replacing the older CLUSTER/VACUUM FULL spellings while retaining them for compatibility; automatic I/O worker scaling; parallel autovacuum index work; new autovacuum scoring and monitoring views; changed progress reporting; query-scan visibility-map improvements; LZ4 as the default TOAST compression; and WAIT for standby LSN consistency. The same notes identify migration incompatibilities, so review the full target-version notes before upgrading. Do not assume a setting/view/command exists on PG18 or a provider that has not adopted PG19.

## Primary sources: PostgreSQL

- [Documentation index, current](https://www.postgresql.org/docs/current/) — opened; current route resolved to PostgreSQL 19.
- [Performance tips](https://www.postgresql.org/docs/current/performance-tips.html) — opened; EXPLAIN and planner statistics.
- [Indexes](https://www.postgresql.org/docs/current/indexes.html) — opened; access methods and index design.
- [Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) — opened; estimate/actual interpretation and ANALYZE caveats.
- [Monitoring database activity](https://www.postgresql.org/docs/current/monitoring.html) — opened; monitoring overview.
- [Routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) — opened; vacuum, analyze, visibility map, wraparound, autovacuum.
- [MVCC and concurrency control](https://www.postgresql.org/docs/current/mvcc.html) — opened; isolation and locks.
- [Server configuration](https://www.postgresql.org/docs/current/runtime-config.html) and [resource consumption](https://www.postgresql.org/docs/current/runtime-config-resource.html) — opened; settings and memory/workers.
- [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html) — opened; extension requirements and query statistics.
- [Table partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html) — opened; declarative partitioning and pruning.
- [High availability, load balancing, replication](https://www.postgresql.org/docs/current/high-availability.html) — opened.
- [pgbench](https://www.postgresql.org/docs/current/pgbench.html) — opened; repeatable database-level load testing.
- [Release notes](https://www.postgresql.org/docs/current/release.html), [PostgreSQL 19 release notes](https://www.postgresql.org/docs/current/release-19.html), and [versioning policy](https://www.postgresql.org/support/versioning/) — opened; support status and migration review.
- [Storage page layout](https://www.postgresql.org/docs/current/storage-page-layout.html), [TOAST](https://www.postgresql.org/docs/current/storage-toast.html), [HOT](https://www.postgresql.org/docs/current/storage-hot.html), [WAL](https://www.postgresql.org/docs/current/wal-intro.html), and [cumulative statistics](https://www.postgresql.org/docs/current/monitoring-stats.html) — opened for physical storage and telemetry details.
- [PostgreSQL source repository](https://github.com/postgres/postgres) — checked as the upstream source tree; release tags and commits are useful when release-note summaries do not explain a behavior.
- [PostgreSQL 19 announcement](https://www.postgresql.org/about/news/postgresql-19-released-3449/) and [progress reporting](https://www.postgresql.org/docs/current/progress-reporting.html) — checked for release date and current REPACK/VACUUM progress fields.

## Primary sources: Prisma

- [Prisma ORM documentation](https://www.prisma.io/docs/orm) and [release status](https://www.prisma.io/docs/orm/release-status) — opened; Prisma 8 RC and Prisma 7 support snapshot.
- [Prisma reference documentation](https://www.prisma.io/docs/orm/reference) — official routing index.
- [Query optimization and performance](https://www.prisma.io/docs/orm/v7/prisma-client/queries/advanced/query-optimization-performance) — opened; Prisma 7 query diagnostics and optimization.
- [Database connections](https://www.prisma.io/docs/orm/v7/prisma-client/setup-and-configuration/databases-connections) and [connection pool](https://www.prisma.io/docs/orm/v7/prisma-client/setup-and-configuration/databases-connections/connection-pool) — opened; Prisma 7 driver-owned pool behavior.
- [Driver adapters](https://www.prisma.io/docs/orm/v7/core-concepts/supported-databases/database-drivers), [Prisma Client API](https://www.prisma.io/docs/orm/v7/reference/prisma-client-reference), [relation queries](https://www.prisma.io/docs/orm/v7/prisma-client/queries/relation-queries), and [transactions/batch queries](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions) — official versioned references.
- [Upgrade to Prisma 7](https://www.prisma.io/docs/guides/upgrade-prisma-orm/v7), [upgrade to Prisma 8](https://www.prisma.io/docs/guides/upgrade-prisma-orm), [Prisma 7 release notes](https://github.com/prisma/prisma/releases), and [Prisma repository](https://github.com/prisma/prisma) — checked for breaking changes and current development status.
- [TypedSQL](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/typedsql), [raw SQL](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql), [pagination](https://www.prisma.io/docs/orm/v7/prisma-client/queries/pagination), [aggregations](https://www.prisma.io/docs/orm/v7/prisma-client/queries/aggregation-grouping-summarizing), [schema indexes](https://www.prisma.io/docs/orm/v7/prisma-schema/data-model/indexes), [Prisma Migrate](https://www.prisma.io/docs/orm/v7/prisma-migrate), [custom migrations](https://www.prisma.io/docs/orm/v7/prisma-migrate/workflows/customizing-migrations), and [unsupported database features](https://www.prisma.io/docs/orm/v7/prisma-migrate/workflows/unsupported-database-features) — checked as the versioned implementation references. TypedSQL and relation-load strategies remain Preview in the Prisma 7 docs checked. Some old route names redirect; follow the current official link.
- [Prisma v7 database-feature matrix](https://www.prisma.io/docs/orm/v7/reference/database-features) — checked for the schema/Client/Migrate support split: partial indexes require Preview; PostgreSQL `INCLUDE` and expression indexes are not yet representable in the schema; PostgreSQL access methods have differing schema support.

## Complementary and secondary sources

- [Use The Index, Luke!](https://use-the-index-luke.com/) — SQL index/query concepts.
- [pganalyze documentation](https://pganalyze.com/docs) — observability and PostgreSQL diagnostics.
- [PostgreSQL Wiki: Performance Optimization](https://wiki.postgresql.org/wiki/Performance_Optimization) — community checklist; verify advice against current upstream documentation.
- [PgBouncer configuration](https://www.pgbouncer.org/config.html) — pooling modes and session feature compatibility.
- [node-postgres pool sizing](https://node-postgres.com/guides/pool-sizing) and [Pool API](https://node-postgres.com/apis/pool) — Node driver behavior; Prisma 7 adapter options still require Prisma's adapter documentation.
- [MySQL 8.4 optimization](https://dev.mysql.com/doc/refman/8.4/en/optimization.html) — secondary engine coverage.
- [SQLite query planner](https://www.sqlite.org/queryplanner.html) and [optimizer overview](https://www.sqlite.org/optoverview.html) — secondary engine coverage.
- [Redis documentation](https://redis.io/docs/latest/) and [MongoDB manual](https://www.mongodb.com/docs/manual/) — complementary data-system behavior.
- [Agent Skills specification](https://agentskills.io/specification) — opened; directory, frontmatter, progressive resource structure.

## Research method and limits

Official documentation, version/support pages, and release notes were preferred over blog summaries. Current documentation was resolved on the check date, not copied into this skill. Supplementary tuning suggestions are framed as hypotheses to benchmark. This source list does not guarantee the availability of an extension or feature on a managed provider, nor does it replace checking minor-version release notes for a live target.

All 33 user-supplied URLs were checked on the date above: 32 returned HTTP 200 through the local link checker; the MySQL documentation returned 403 to that checker but opened successfully in the documentation browser. The supplied Prisma GitHub URLs redirected to the canonical github.com/prisma/orm repository. No dead source link was found.
