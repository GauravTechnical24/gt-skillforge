# AGENTS.md (SQLite)
Stack: SQLite 3.54 · WAL
Rules: `PRAGMA journal_mode=WAL; foreign_keys=ON; busy_timeout`; one writer at a time, keep write transactions short; use STRICT tables where possible; back up with the backup API or `VACUUM INTO`, not by copying a live file.
Skills to use: sqlite.
