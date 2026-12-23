---
name: django-data-perf
description: Use when optimizing Django ORM and database access: N+1 fixes, select_related, prefetch_related, annotations, indexes, bulk operations, caching, async views and Celery.
---
# Django data and performance

## Find the problem first
- Count queries: `django-debug-toolbar` (dev), `assertNumQueries` (tests), `connection.queries` or slow-query logging in Postgres/MySQL (prod).
- `queryset.explain(analyze=True)` for the plan. Add an index only for a measured pattern.

## ORM fixes
- N+1: `select_related()` for FK/OneToOne (JOIN), `prefetch_related()` for reverse/M2M (second query), `Prefetch("rel", queryset=...)` to filter.
- Fetch less: `.only()`, `.defer()`, `.values()`/`.values_list()` for read-only lists, `.exists()` instead of `if qs`, `.count()` instead of `len(qs)`.
- Aggregate in the database: `annotate(Count/Sum/Exists)`, `Subquery`, `F()` expressions, conditional aggregates with `filter=Q(...)`.
- Writes: `bulk_create`, `bulk_update`, `update()`/`delete()` on querysets (skip signals and `save()`, know that). Use `batch_size`.
- Iteration over big sets: `.iterator(chunk_size=...)`. Pagination with keyset/cursor for deep pages.
- Concurrency: `select_for_update()` inside `transaction.atomic`; `F()` for counters; unique constraints for idempotency (`get_or_create` needs one).

## Indexes
`Meta.indexes = [models.Index(fields=[...])]`, partial indexes with `condition=`, covering with `include=` (Postgres). Order columns by equality first, then range/sort. Remember every index slows writes.

## Caching
- Per-view/fragment cache for stable content; low-level cache for expensive queries with explicit keys and invalidation on write. Use Redis/Valkey in production; never local-memory cache with multiple workers for shared state.
- Cache key must include everything that changes the result (user, locale, filters).

## Async and background work
- Async views help only when they await async I/O. ORM calls in async views use the async API (`aget`, `afilter`, `async for`) or `sync_to_async`; do not call sync ORM directly in async code.
- Long tasks (email, reports, webhooks) go to a queue (Celery, Django-Q, RQ, or Django's task framework if your version provides it). Pass IDs, not objects. Make tasks idempotent and retry-safe; use `transaction.on_commit` to enqueue after the DB commit.

## Database settings
`CONN_MAX_AGE` or a pooler (PgBouncer) / built-in connection pooling for Postgres where supported; `ATOMIC_REQUESTS` only if you accept the lock time; statement timeouts set at the DB role.

## Done
Query count per list/detail endpoint is bounded and tested · indexes justified by EXPLAIN · no blocking work in the request path.
