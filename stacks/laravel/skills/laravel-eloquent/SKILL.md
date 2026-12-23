---
name: laravel-eloquent
description: Use when working with Eloquent and migrations in Laravel: relationships, eager loading, scopes, casts, factories, query builder, transactions, chunking, indexes and zero-downtime schema changes.
---
# Eloquent and database

## Models
```php
class Order extends Model {
    protected $fillable = ['customer_id', 'status', 'total'];
    protected function casts(): array {
        return ['status' => OrderStatus::class, 'total' => 'decimal:2', 'paid_at' => 'immutable_datetime'];
    }
    public function customer(): BelongsTo { return $this->belongsTo(Customer::class); }
    public function lines(): HasMany { return $this->hasMany(OrderLine::class); }
    public function scopePaid(Builder $q): void { $q->whereNotNull('paid_at'); }   // or #[Scope] attribute in newer versions
}
```
- Enum casts, `immutable_datetime`, encrypted casts for sensitive fields, `AsCollection`/`AsArrayObject` for JSON.
- Hide secrets from serialization (`$hidden`) but still expose through API Resources deliberately.
- Money as integer minor units or `decimal` columns, never floats.

## Avoid N+1
```php
Order::with(['customer:id,name', 'lines.product'])->paid()->latest()->paginate(25);
```
- `with()` for known needs, `load()`/`loadMissing()` after the fact, `withCount()`/`withSum()` for aggregates, `select` only needed columns.
- Turn on `Model::preventLazyLoading(! app()->isProduction())` and `Model::shouldBeStrict()` in `AppServiceProvider` (dev/test) so mistakes throw.
- Use `paginate()` / `cursorPaginate()` (large tables) always capped; `chunkById()`/`lazyById()` for batch processing (not `chunk()` while updating the filtered column); `upsert()`, `insert()` for bulk (skips events).
- Complex reports: query builder or raw SQL with bindings (`DB::select('... where id = ?', [$id])`); never concatenate input.

## Relationships and integrity
Foreign keys in migrations (`foreignId()->constrained()->cascadeOnDelete()` chosen deliberately), unique indexes for business uniqueness (and handle the violation: `firstOrCreate` is not atomic without a unique index). Pivot tables with composite uniqueness. Polymorphic relations only with a clear need.

## Transactions and concurrency
`DB::transaction(fn () => ...)` (with attempts for deadlocks); `lockForUpdate()` for contended rows; atomic counters with `increment()`; optimistic checks with version columns when needed; locks via `Cache::lock()` for cross-process mutual exclusion.

## Migrations
```php
Schema::table('orders', function (Blueprint $t) {
    $t->string('reference', 32)->nullable()->after('id');
    $t->index(['customer_id', 'created_at']);
});
```
- Small, reversible (`down()`) where practical; never edit a migration already run in shared environments, add a new one. Name indexes/constraints consistently.
- Zero-downtime: add nullable column -> deploy code writing both -> backfill in a queued job/command -> add constraint -> remove old. Adding indexes on big tables: use the engine's online/concurrent option (`->algorithm('concurrently')` on Postgres via raw statements where needed).
- Review SQL: `php artisan migrate --pretend`. Backups before destructive migrations; ask before running on production.
- `php artisan model:show Order` and `db:show` inspect the schema.

## Factories and seeding
Factories for every model (`HasFactory`, states for variants); seeders only for reference data in production, demo data in local; keep tests creating their own data.

## Performance
Index every foreign key and filter/sort column; verify with `EXPLAIN`; cache expensive reads (`Cache::remember` with explicit keys + invalidation); queue heavy writes; use read replicas (`read`/`write` connections) knowingly (replication lag).
