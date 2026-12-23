# AGENTS.md (PostgreSQL)
Stack: PostgreSQL 19 (17/18 common)
Rules: migrations via the project's tool, never ad-hoc DDL on prod; add indexes `CONCURRENTLY`; pool connections; `timestamptz` and `uuid`/identity keys; RLS for multi-tenant data; check `EXPLAIN (ANALYZE, BUFFERS)` before and after tuning.
Skills to use: postgres, postgres-ops.
