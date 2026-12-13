-- Read-only index inventory and potential B-tree prefix overlap for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file index-analysis.sql
-- Requires catalog/statistics visibility; no extension required.
-- Cost: catalog/statistics reads and relation size lookups for user indexes.
-- idx_scan is a counter since stats reset, not proof that an index is safe to remove.
-- Overlap output is a review candidate only; never drop automatically.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

\echo === Index size, definition, validity, and observed use ===
SELECT s.schemaname,
       s.relname AS table_name,
       s.indexrelname AS index_name,
       am.amname AS access_method,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS index_size_now,
       s.idx_scan,
       s.idx_tup_read,
       s.idx_tup_fetch,
       i.indisunique,
       i.indisprimary,
       i.indisvalid,
       i.indisready,
       pg_get_indexdef(s.indexrelid) AS index_definition
FROM pg_stat_user_indexes AS s
JOIN pg_index AS i ON i.indexrelid = s.indexrelid
JOIN pg_class AS ic ON ic.oid = s.indexrelid
JOIN pg_am AS am ON am.oid = ic.relam
ORDER BY pg_relation_size(s.indexrelid) DESC
LIMIT 100;

\echo === Possible B-tree prefix overlaps: manual review required ===
WITH indexes AS (
  SELECT i.indexrelid,
         i.indrelid,
         i.indnkeyatts,
         i.indnatts,
         i.indisunique,
         i.indisprimary,
         i.indpred,
         am.amname,
         pg_get_indexdef(i.indexrelid, 1, true) AS first_key,
         pg_get_indexdef(i.indexrelid) AS definition
  FROM pg_index AS i
  JOIN pg_class AS c ON c.oid = i.indexrelid
  JOIN pg_am AS am ON am.oid = c.relam
  WHERE am.amname = 'btree'
)
SELECT ns.nspname AS schema_name,
       tbl.relname AS table_name,
       small.indexrelid::regclass AS possible_narrow_index,
       large.indexrelid::regclass AS possible_wider_index,
       small.first_key AS matching_first_key,
       small.definition AS narrow_definition,
       large.definition AS wider_definition,
       'Candidate only: compare predicates, ordering, operator classes, constraints, workload, and stats reset window.' AS review_note
FROM indexes AS small
JOIN indexes AS large
  ON large.indrelid = small.indrelid
 AND large.indnkeyatts > small.indnkeyatts
 AND large.first_key = small.first_key
 AND large.indpred IS NULL
JOIN pg_class AS tbl ON tbl.oid = small.indrelid
JOIN pg_namespace AS ns ON ns.oid = tbl.relnamespace
WHERE small.indpred IS NULL
  AND small.indnatts = small.indnkeyatts
  AND NOT small.indisunique
  AND NOT small.indisprimary
  AND NOT large.indisunique
  AND NOT large.indisprimary
ORDER BY ns.nspname, tbl.relname, small.indexrelid::regclass::text;

COMMIT;
