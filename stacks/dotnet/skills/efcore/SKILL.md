---
name: efcore
description: Use when working with Entity Framework Core 10/11: DbContext, entity configuration, migrations, queries, tracking, N+1, concurrency, bulk operations, raw SQL and performance.
---
# EF Core

## DbContext
- Register with `AddDbContext<AppDb>(o => o.UseNpgsql(...))` (scoped); use `AddDbContextPool` for hot paths; **one context per unit of work**, never share across threads. For workers, create scopes via `IDbContextFactory<T>`.
- Configure with `IEntityTypeConfiguration<T>` classes (Fluent API) applied by `ApplyConfigurationsFromAssembly`; explicit max lengths, required, precision (`HasPrecision(18,2)`), indexes, `HasConversion` for enums-as-strings and value objects, owned types for value objects.
- Nullable reference types drive required/optional columns; keep them consistent with the schema.

## Queries
- Reads: `AsNoTracking()` (or `AsNoTrackingWithIdentityResolution`), **project to DTOs** with `Select` so only needed columns load. Filter and page in SQL, not after `ToList()`.
- **N+1**: `Include/ThenInclude` for needed graphs, `AsSplitQuery()` for multiple collections (avoids cartesian explosion), or projection. Never lazy-load proxies in web code.
- `ExecuteUpdateAsync`/`ExecuteDeleteAsync` for set-based changes without loading entities. `AddRange`+one `SaveChangesAsync` batches inserts.
- Compiled queries (`EF.CompileAsyncQuery`) only for measured hot paths. `EF.Functions` (`Like`, `ILike`, JSON) for provider features.
- Raw SQL: `FromSql($"... {param}")` (interpolated = parameterized) or `FromSqlRaw` with parameters; **never string-concatenate**.
- Log generated SQL in dev (`LogTo`/`EnableSensitiveDataLogging` dev only); check `ToQueryString()`; use `EXPLAIN` on the real DB.

## Concurrency and transactions
- Optimistic concurrency: `[Timestamp]`/`IsRowVersion()` or a concurrency token; handle `DbUpdateConcurrencyException`.
- `SaveChanges` is already transactional; explicit transactions (`Database.BeginTransactionAsync`) for multi-step units; execution strategies (`EnableRetryOnFailure`) require wrapping the whole unit in `strategy.ExecuteAsync`.
- No remote calls inside a transaction; use an outbox for events.

## Migrations
```bash
dotnet ef migrations add AddOrders -p src/Data -s src/Api
dotnet ef migrations script --idempotent -o migrate.sql      # review before prod
dotnet ef database update                                    # dev only
```
- **Read every migration** (renames are generated as drop+add; data loss). Commit them. Apply in prod via the generated idempotent script or a migration bundle (`dotnet ef migrations bundle`) in the release pipeline, not `Database.Migrate()` at startup of many instances.
- Zero-downtime: expand/contract; add nullable first, backfill, then constrain.
- Test migrations against a real engine (Testcontainers), not the in-memory provider.

## Modeling rules
Aggregates with private setters/factory methods; no public collections mutated from outside; strongly typed IDs optional; soft delete via global query filters only if the requirement is real (and remember `IgnoreQueryFilters`); audit columns set in `SaveChanges` interceptors.

## Providers
Npgsql (PostgreSQL), Pomelo/MySQL provider, SQL Server, SQLite (dev/tests of simple logic only): check provider support for the EF Core version before upgrading EF.

## Done
No N+1 (verified by logs/tests) · migrations reviewed · indexes for filter/sort columns · no entities in API contracts.
