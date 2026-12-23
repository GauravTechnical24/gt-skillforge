---
name: postgres
description: Use for PostgreSQL: data types, JSONB, indexes, constraints, row-level security, extensions, connection pooling, performance, backups, upgrades.
---

# PostgreSQL

Versions (checked 2026-12-22): see `references/versions.md` (PostgreSQL 19 GA on 2026-11-19; 18.x current minor line; follow the supported set 14-18 + 19 on postgresql.org/support/versioning).

- **Types:** `timestamptz`, `text`, `numeric` for exact decimals, `uuid`, `boolean`, `jsonb` for semi-structured data (not as a substitute for columns), enums sparingly (altering is awkward) or lookup tables, arrays only for small bounded lists, `GENERATED ... AS IDENTITY` over `serial`.
- **Indexes:** B-tree default; GIN for `jsonb`/arrays/full-text; BRIN for huge append-only tables; `pg_trgm` for fuzzy search; partial and covering (`INCLUDE`) indexes; build in production with `CREATE INDEX CONCURRENTLY`.
- **Integrity:** FKs, `CHECK`, `UNIQUE`, exclusion constraints; use transactions; `ON CONFLICT` for upserts.
- **Row-level security:** `ALTER TABLE … ENABLE ROW LEVEL SECURITY` plus policies per command/role; test policies as the real role; remember table owners and `BYPASSRLS` roles skip RLS; views run with the owner's rights unless `security_invoker = true`.
- **Connections:** pool (PgBouncer or the platform pooler); small pools per app instance (tens, not hundreds); prepared statements need session-mode or a pooler that supports them; set `statement_timeout`, `idle_in_transaction_session_timeout`.
- **Performance:** `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, autovacuum healthy (watch bloat/long transactions), `ANALYZE` after bulk loads, avoid `OFFSET` deep paging, partition very large time-series tables.
- **Ops:** PITR backups (test restores), minor upgrades are binary-only and cumulative (apply security releases promptly); major upgrades via `pg_upgrade` or logical replication in a rehearsed plan.
- **Extensions:** enable only what is needed and supported by the host (`pgcrypto`, `pg_trgm`, `postgis`, `pgvector`).
Engine-neutral schema and migration rules also apply. Hosted Postgres platforms add their own auth and RLS tooling.
