---
name: sqlite
description: Use for SQLite in apps, edge and embedded use: WAL mode, pragmas, schema/migrations, concurrency limits, drivers (better-sqlite3, libSQL, mobile), backups.
---

# SQLite

- **Version:** 3.54.x current (3.54.1 on 2026-10-16); 3.53 added fixes for stale expression indexes and a WAL-reset corruption fix (3.53.1): use a build that includes it (bundled libraries lag; check the library's SQLite version). Release cadence is about every 6 months. 3.52 ALTER TABLE can add/remove `NOT NULL`/`CHECK` constraints (features were folded into 3.53).
- **Connection setup (each connection):** `PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON; PRAGMA busy_timeout = 5000; PRAGMA synchronous = NORMAL;` (FKs are off by default!).
- **Concurrency:** many readers, **one writer**: keep write transactions short, use `BEGIN IMMEDIATE` for write transactions, one writer connection + reader pool in servers; don't share a connection across threads unless the driver says it is safe.
- **Types:** dynamic typing: declare `STRICT` tables for enforcement; store time as ISO-8601 UTC text or integer epoch; money as integer minor units; booleans as 0/1.
- **Schema/migrations:** `PRAGMA user_version` or a migration tool; SQLite `ALTER TABLE` is limited: for big changes use create-new-table → copy → drop → rename inside a transaction with foreign keys handled.
- **Indexes/queries:** same relational rules as any SQL engine; `EXPLAIN QUERY PLAN`; `ANALYZE`; JSON functions + generated columns for JSON fields; FTS5 for search.
- **Drivers:** Node: `node:sqlite` built-in (check stability on your Node version) or `better-sqlite3`; remote/edge: libSQL/Turso, Cloudflare D1; Flutter: Drift/sqflite; Android: Room; iOS: GRDB or SwiftData; RN/Expo: `expo-sqlite`.
- **Backup:** never copy a live DB file naively: use `VACUUM INTO 'backup.db'`, the online backup API, or Litestream-style replication; keep WAL/SHM files with the DB on disk.
- Not for: high write concurrency across many processes or network filesystems.
