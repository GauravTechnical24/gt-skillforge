---
name: laravel-core
description: Use when building Laravel 13 apps: structure, routing, controllers, Form Requests, services/actions, Blade, config, queues, events, scheduling, Artisan and upgrade notes.
---
# Laravel core

## Version facts
Laravel 13 (released 2026-03-17) requires PHP 8.3+ (check `composer.json` for the supported upper bound), has bug fixes to Q3 2027 and security fixes to March 2028, and ships a first-party Laravel AI SDK and stronger PHP-attribute support. Laravel 12 security fixes run to 2027-02-24; Laravel 11 and older are end of life or security-only. The 13 upgrade is small for most apps: follow the official upgrade guide.

## Structure and flow
`routes/web.php|api.php` -> controller -> Form Request (validation + authorize) -> Action/Service -> Eloquent -> API Resource/Blade view. Keep controllers thin (single-action or resource controllers). Put business logic in `app/Actions` or `app/Services` classes with constructor-injected dependencies; domain events for side effects.

## Rules
- **Validation in Form Requests** (`php artisan make:request`); use `$request->validated()`, never `$request->all()`. Rules as arrays; `Rule::` objects; custom rules for domain checks.
- **Mass assignment**: use `$fillable` (explicit) or form-validated arrays; never `$guarded = []` on user-facing models.
- Config: access via `config('x.y')`; `env()` only inside `config/*.php` (it returns null once config is cached). `php artisan config:cache route:cache event:cache view:cache` in production deploy.
- Routing: named routes, route-model binding (scoped bindings for nested resources), route groups with middleware; `Route::apiResource`. Throttle public/auth routes (`throttle:` middleware / `RateLimiter::for`).
- Dependency injection via the container: type-hint in constructors/methods; bind interfaces in a service provider; avoid facades inside domain logic you want to unit-test (they are mockable but hide dependencies).
- Responses: API Resources (`JsonResource`) for JSON, never return models with hidden/internal fields; consistent error format through the exception handler (`bootstrap/app.php` `withExceptions`).
- Blade: `{{ }}` escapes; `{!! !!}` only for trusted, sanitized HTML. Components over `@include` for reuse.
- Localization via `__()`; dates in UTC stored, formatted at the edge (Carbon).

## Queues, events, scheduling
- Slow/unreliable work (mail, webhooks, reports, API calls) goes to **queued jobs** (`ShouldQueue`): idempotent, small payloads (IDs, not models with state), `tries`, `backoff`, `timeout`, `failed()`; use `ShouldBeUnique` / `WithoutOverlapping` where needed. Run workers under a supervisor (Horizon for Redis) and restart them on deploy (`queue:restart`).
- Dispatch after commit: `->afterCommit()` or `DB::afterCommit(...)`.
- Scheduler: define in `routes/console.php`, one cron entry `* * * * * php artisan schedule:run`; `onOneServer()` in multi-node.
- Events/listeners (queued) for decoupled reactions; observers sparingly.

## Artisan and tooling
`php artisan make:*` generators; `php artisan about`; `route:list`; `tinker` for exploration (not prod data changes); Pint for style; Larastan for static analysis; `php artisan test`. Use `php artisan migrate --pretend` to inspect SQL.

## Security basics
CSRF on web routes (default); `APP_KEY` set and secret; `APP_DEBUG=false` in prod; never commit `.env`; policies for authorization; signed URLs for temporary access; file uploads stored with generated names on a private disk.

## Done
Form Requests validate · policies tested · no N+1 · config cached without `env()` usage · queues idempotent · `php artisan test` and Pint pass.
