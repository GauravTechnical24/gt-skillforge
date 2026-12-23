---
name: laravel-testing
description: Use when testing Laravel apps: Pest or PHPUnit feature and unit tests, factories, RefreshDatabase, HTTP tests, fakes for queue/mail/events, parallel testing, Dusk and CI.
---
# Laravel testing

Use Pest or PHPUnit as the project does (`tests/Feature`, `tests/Unit`). Run: `php artisan test`, `php artisan test --filter=OrderTest`, `--parallel`, `--coverage --min=80` (needs Xdebug/PCOV).

## Feature tests (HTTP through the whole stack)
```php
it('creates an order for the user', function () {
    $user = User::factory()->create();
    Queue::fake(); Mail::fake();

    $this->actingAs($user)->postJson('/api/v1/orders', ['items' => [['sku' => 'A1', 'qty' => 2]]])
        ->assertCreated()
        ->assertJsonPath('data.status', 'pending');

    $this->assertDatabaseHas('orders', ['customer_id' => $user->id]);
    Queue::assertPushed(SendOrderConfirmation::class);
});

it('forbids reading another user\'s order', function () {
    $order = Order::factory()->create();
    $this->actingAs(User::factory()->create())->getJson("/api/v1/orders/{$order->id}")->assertForbidden();
});
```
- Cover: success, validation (`assertJsonValidationErrors`), unauthenticated (401), unauthorized (403), not found, and edge cases.
- Fakes: `Queue::fake()`, `Mail::fake()`, `Notification::fake()`, `Event::fake()`, `Bus::fake()`, `Storage::fake('s3')`, `Http::fake([...])` (assert with `Http::assertSent`), `Carbon::setTestNow()` / `$this->travel()` for time.

## Database
- `RefreshDatabase` (migrate once, transaction per test) or `LazilyRefreshDatabase`; use the **same DB engine as production** in CI (SQLite in-memory is fine only for logic that does not depend on engine-specific SQL/JSON/locking).
- Factories with states (`User::factory()->admin()->create()`); create only what the test needs; no shared seeded state between tests.
- Assert queries: `DB::enableQueryLog()` or `$this->assertQueryCount()`-style helpers to guard against N+1; `Model::shouldBeStrict()` in tests catches lazy loading.

## Unit tests
Plain PHP classes (actions, value objects, calculators): no framework boot; construct with fakes. Keep the majority of logic testable this way.

## Jobs, commands, scheduling
Test jobs by calling `handle()` with fakes or `dispatch_sync`; commands with `$this->artisan('x')->expectsOutput(...)->assertExitCode(0)`; scheduled tasks by asserting registration (`php artisan schedule:list`) and testing the command.

## Browser tests
Dusk (or Playwright externally) for critical journeys only (login, checkout); slow and brittle, keep few; run in CI with a headless browser.

## Config and speed
`phpunit.xml`: `APP_ENV=testing`, `CACHE_STORE=array`, `QUEUE_CONNECTION=sync`, `MAIL_MAILER=array`, `BCRYPT_ROUNDS=4`; `--parallel` with a per-process DB; avoid `sleep`.

## Rules
Bug fix = failing test first · no real HTTP/mail/queue in tests (fake them) · no testing framework internals · do not weaken assertions to pass · static analysis (Larastan) and Pint run in CI before tests.
