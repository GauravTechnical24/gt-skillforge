# AGENTS.md (MySQL)
Stack: MySQL 9.7 LTS or 8.4 LTS · InnoDB · utf8mb4
Rules: utf8mb4 everywhere; explicit collation; no implicit type conversions in WHERE; online DDL where supported and tested on a copy; check `EXPLAIN` and slow log; 8.0 is EOL, plan upgrades.
Skills to use: mysql.
