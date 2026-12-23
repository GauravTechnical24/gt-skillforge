---
name: postgres-ops
description: Use when operating PostgreSQL: connection pooling, backups and PITR, replication, vacuum, monitoring, locks, safe migrations, major-version upgrades and incident triage.
---
# PostgreSQL operations

Version note: PostgreSQL 19 went GA 2026-11-19; supported minors at that time were 18.7, 17.12, 16.16, 15.20, 14.25. Stay on the latest minor of your major (minors are patch/security only, no data migration). Check `SELECT version();` and the support policy for your major's EOL date.

## Connections and pooling
- `max_connections` is not a scaling knob: each connection costs memory. Use a pooler (PgBouncer in transaction mode, or the platform's pooler) and size app pools so `pool size x instances <= available connections`.
- Transaction pooling breaks session state (`SET`, advisory session locks, `LISTEN`, prepared statements in some modes): design around it.
- Set `statement_timeout`, `lock_timeout`, `idle_in_transaction_session_timeout` per role.

## Backups and recovery
- Logical (`pg_dump`/`pg_restore`) for small DBs and migrations; **physical base backups + WAL archiving** (pgBackRest, Barman, or the managed service's PITR) for production. A backup you never restored is not a backup: schedule restore drills and record RTO/RPO.
- Keep backups encrypted, off-host, with retention policy; protect them like production data.

## Replication and HA
Streaming replication (async by default; sync for zero data loss at a latency cost); read replicas lag (read-your-writes needs care); failover via Patroni or the managed service; logical replication for upgrades/selective sync (sequences and DDL are not replicated automatically).

## Vacuum, bloat, statistics
- Autovacuum must keep up: watch `n_dead_tup`, `last_autovacuum`, table bloat, long transactions that hold back cleanup (`pg_stat_activity` with `xact_start`). Tune per hot table (`autovacuum_vacuum_scale_factor`, cost limits), never disable it.
- `ANALYZE` after bulk loads; `pg_stat_statements` for top queries by total time; `auto_explain` for slow plans.
- Transaction ID wraparound: monitor `age(datfrozenxid)`.

## Locks and incidents
```sql
-- who is blocked and by whom
select pid, pg_blocking_pids(pid) as blockers, state, wait_event_type, wait_event, query
from pg_stat_activity where cardinality(pg_blocking_pids(pid)) > 0;
```
Triage order: connections saturated? long-running/idle-in-transaction sessions? lock chains? replication lag? disk full (WAL accumulation from a stuck replication slot)? recent deploy/migration? Cancel with `pg_cancel_backend(pid)` before `pg_terminate_backend(pid)`; get approval before killing production sessions.

## Safe migrations
- `CREATE INDEX CONCURRENTLY` (cannot run inside a transaction block), `ADD CONSTRAINT ... NOT VALID` then `VALIDATE CONSTRAINT`, add columns nullable (fast), backfill in batches, then `SET NOT NULL` after a validated `CHECK`. Set `lock_timeout` for DDL and retry; avoid table rewrites (`ALTER COLUMN TYPE`) on big tables without a plan.
- Expand/contract across deploys; rehearse on a production-sized copy.

## Major upgrades
Plan: read release notes (removed features, changed defaults), test the app on the new major in staging, choose `pg_upgrade` (fast, in-place, `--link` with care) or logical replication (near-zero downtime), run `ANALYZE` after, keep the old cluster until verified, have a rollback path. Check extension compatibility first.

## Monitoring
Alert on: replication lag, connection saturation, disk and WAL growth, long transactions, autovacuum lag, wraparound age, error rates, cache hit ratio trends, slow query count. Dashboards from `pg_stat_*` views via your monitoring stack.

## Security
`scram-sha-256` auth, TLS, least-privilege roles (no app superuser), `REVOKE` default public schema create, `pg_hba.conf` restricted, secrets rotation, audit extension (`pgaudit`) where required, RLS for multi-tenant data.
