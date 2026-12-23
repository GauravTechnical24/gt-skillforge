---
name: laravel-api-auth
description: Use when building Laravel APIs and authentication: Sanctum, Passport or Fortify/Breeze, API Resources, policies, gates, rate limiting, versioning, CORS and OpenAPI docs.
---
# Laravel APIs and authentication

## Pick one auth approach
- **Sanctum**: first-party SPA (cookie session + CSRF) and simple personal access tokens for mobile/third-party scripts. Default choice for most apps.
- **Passport** (OAuth2 server): only when you need full OAuth2 flows for third-party clients.
- **Starter kits / Fortify / Breeze**: login, registration, password reset, email verification, 2FA for web apps.
- External IdP (OIDC) when the org has one; validate tokens via a maintained package.
Use the one already in `composer.json`. Do not stack several.

## API design
```php
Route::prefix('v1')->middleware(['auth:sanctum', 'throttle:api'])->group(function () {
    Route::apiResource('orders', OrderController::class);
});

class OrderController extends Controller {
    public function store(StoreOrderRequest $request, CreateOrder $action): JsonResponse {
        $order = $action->handle($request->user(), $request->validated());
        return OrderResource::make($order)->response()->setStatusCode(201);
    }
}
```
- **API Resources** shape output (`JsonResource`, `ResourceCollection`); `whenLoaded()` for relations so lists don't trigger lazy loads; never return raw models.
- Form Requests validate and authorize; consistent 422 shape; custom exception rendering for 401/403/404/429 as JSON when `Accept: application/json` or `/api/*`.
- Pagination (`paginate`/`cursorPaginate`, capped), filtering/sorting through whitelisted fields (Spatie Query Builder or manual), versioned URL prefix, idempotency keys for payments/creates.
- Docs: OpenAPI via Scramble or L5-Swagger; keep examples accurate.

## Authorization
- **Policies** per model (`php artisan make:policy OrderPolicy --model=Order`), `authorizeResource` or `$this->authorize()` in controllers, `Gate::define` for non-model abilities. **Every query scoped to the owner/tenant** (`$request->user()->orders()`), plus a policy check. Test that user A cannot read/update user B's records (expect 403/404).
- Roles/permissions with a maintained package (spatie/laravel-permission) if needed; check permissions, not role names, in code.

## Tokens and sessions
- Sanctum tokens: abilities (scopes), expiration (`sanctum.expiration`), revoke on logout/password change, store hashed (default). Never put tokens in URLs or logs.
- SPA: `SANCTUM_STATEFUL_DOMAINS`, `SESSION_DOMAIN`, CORS `supports_credentials` with explicit origins, CSRF cookie endpoint.
- Passwords: `Hash::make` (bcrypt/argon2id), rules via `Password::min(12)->uncompromised()`, throttle login (`RateLimiter`), verify emails, optional 2FA.

## Hardening
Rate limits: `RateLimiter::for('api', fn ($r) => Limit::perMinute(60)->by($r->user()?->id ?: $r->ip()))`, stricter on auth routes. CORS in `config/cors.php` with explicit origins. Trusted proxies configured (`trustProxies`) only for your LB. Validate and size-limit uploads. Log auth events; never log tokens/passwords.

## Tests
`actingAs($user, ['orders:write'])` with Sanctum, `postJson`, `assertCreated`, `assertJsonValidationErrors`, `assertForbidden`; test unauthenticated (401), wrong owner (403/404), validation (422), throttling (429), and Resource JSON structure (`assertJsonStructure`).
