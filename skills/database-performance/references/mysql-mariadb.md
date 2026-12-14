# MySQL and MariaDB: secondary coverage

Check exact MySQL or MariaDB server and storage-engine versions. Do not transfer PostgreSQL planner, MVCC, lock, DDL, or statistics assumptions directly.

## Query plans and indexes

Use EXPLAIN for chosen plan and EXPLAIN ANALYZE where supported to execute and measure safely; format options and behavior vary by release. Inspect actual rows, loops, access type, chosen key, filtered rows, join order, sort/temp work, and optimizer trace when estimates are unclear.

InnoDB B-tree composite indexes follow leftmost-prefix rules for search/order use. Put columns in an order justified by equality/range/order patterns and data distribution. Indexes add write, buffer-pool, redo/undo, and storage cost. Covering/index-condition pushdown can help but must be confirmed in the actual plan.

## InnoDB behavior

InnoDB stores clustered table rows around the primary key; secondary index entries include the primary-key value. A wide primary key therefore multiplies secondary-index storage. MVCC uses undo records and purge to clean old versions; long transactions can delay purge and grow undo history. Buffer-pool working set, redo log, flushing/checkpoint, and row/gap locks affect latency under load.

Deadlocks are expected to be detected and one transaction rolled back. Keep transactions short, access rows in consistent order, and handle deadlock retries idempotently. Gap/next-key locking depends on isolation and index access path.

## Schema and operations

Foreign keys, transaction isolation, JSON, full-text, generated columns, and online DDL differ from PostgreSQL. Online/in-place/instant DDL capability depends on operation, version, row format, and table state; it can still take metadata locks. Set appropriate lock wait bounds and test migrations on a production-shaped copy.

## Prisma and pooling

Prisma 7 uses the MariaDB JavaScript driver adapter for MySQL/MariaDB as documented for the installed version. Adapter defaults/options differ from Prisma 6 and from the PostgreSQL pg adapter. Check connector support, isolation limitations, relation loading, bulk-return operations, and schema/index syntax before assuming portability.

## Validation

Use the MySQL 8.4 optimization manual and current MariaDB release documentation for supported features. Benchmark with representative data, buffer-pool state, concurrency, replication, and DDL. PostgreSQL scripts in this skill are not valid on MySQL/MariaDB.
