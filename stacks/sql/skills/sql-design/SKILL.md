---
name: sql-design
description: Use for relational schema design, indexing, migrations, query tuning, transactions, ORMs (Drizzle, Prisma, etc.) on any SQL database.
---

# SQL design and migrations

- **Schema:** model entities and relations first; primary key on every table (identity/UUIDv7/ULID; don't expose sequential ids if enumeration matters); `NOT NULL` by default; foreign keys with explicit `ON DELETE`; `CHECK` constraints for invariants; unique constraints for natural keys; money as integer minor units or `NUMERIC`, never float; timestamps in UTC (`timestamptz` in Postgres) with `created_at`/`updated_at`.
- **Indexes:** index foreign keys and every column used in `WHERE`/`JOIN`/`ORDER BY` of hot queries; composite index order = equality columns first, then range/sort; partial indexes for sparse conditions; verify with `EXPLAIN (ANALYZE)` instead of guessing; drop unused indexes (writes pay for them).
- **Queries:** select needed columns, no `SELECT *` in app code; avoid N+1 (join or batch); keyset pagination over `OFFSET` for deep pages; parameterized queries only.
- **Transactions:** keep short; choose isolation deliberately; lock rows with `SELECT … FOR UPDATE` for read-modify-write; make writes idempotent; handle deadlock/serialization retries.
- **Migrations:** versioned, forward-only files in the repo, reviewed like code; **expand → migrate → contract** for zero-downtime (add nullable column → backfill in batches → switch code → add constraint → drop old); never edit an applied migration; test on a copy of production-like data; take a backup before destructive changes and ask before running them.
- **ORMs/query builders:** use the one the project has; review generated SQL for hot paths; keep migrations as the source of truth for schema; map DB rows to domain types at the boundary.
- **Security:** least-privilege DB roles (app role cannot DDL), secrets via env, TLS to the DB, backups + restore drill, PII minimization and encryption where required.
Engine specifics (PostgreSQL, MySQL, SQLite) differ in types, locking and DDL: check the engine's docs.
