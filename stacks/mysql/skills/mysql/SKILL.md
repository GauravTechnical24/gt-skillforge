---
name: mysql
description: Use for MySQL and MariaDB-compatible work: InnoDB schema, charset/collation, indexes, JSON, replication basics, version/LTS choice, upgrades.
---

# MySQL

- **Versions (checked 2026-12-22):** MySQL 9.7 LTS (GA 2026-04-21; 9.7.4 in Oct 2026) and 8.4 LTS (8.4.13). **MySQL 8.0 is EOL (April 2026).** Innovation releases now use calendar versions (26.7, 26.10); an LTS series can only be upgraded to the next LTS (8.4 → 9.7), not skipped. Pick an LTS for production. MariaDB is a separate product: check compatibility before assuming features.
- **Engine/charset:** InnoDB only; `utf8mb4` with `utf8mb4_0900_ai_ci` (or the project's collation) set at database level; keep collations consistent across joined columns.
- **Schema:** `BIGINT UNSIGNED` identity or UUID stored as `BINARY(16)`; `DATETIME`/`TIMESTAMP` in UTC; `DECIMAL` for money (or integer minor units); `JSON` columns for flexible data with generated columns + indexes for queried paths; `NOT NULL` by default; strict SQL mode (`STRICT_TRANS_TABLES`, `ONLY_FULL_GROUP_BY`) on.
- **Indexes:** primary key drives clustering (keep it short and monotonic where possible); composite order = equality then range; covering indexes; check with `EXPLAIN ANALYZE`; invisible indexes to test removals.
- **Transactions:** default `REPEATABLE READ`; keep short; consistent lock order to avoid deadlocks; retry on deadlock (1213).
- **Ops:** `mysqldump`/`mysqlpump` logical backups or physical (XtraBackup/Enterprise) with tested restores; binlog + replicas; `max_connections` with a pool; slow query log + Performance Schema.
- **Upgrade:** run the upgrade checker (`mysqlsh util.checkForServerUpgrade`) first, test on a clone, back up, then upgrade in place within supported paths.
- **Security:** least-privilege users, TLS, no `root` for apps, no remote root login, `caching_sha2_password`.
Engine-neutral schema, index and migration rules also apply.
