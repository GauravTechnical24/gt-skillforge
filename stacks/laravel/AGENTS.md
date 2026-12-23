# AGENTS.md (Laravel)
Stack: Laravel 13 · PHP 8.3+ · Eloquent · Pest or PHPUnit
Commands: `php artisan test` · `vendor/bin/pint --test` · `vendor/bin/phpstan analyse` · `php artisan migrate --pretend`
Rules: validation in Form Requests; authorization via Policies/Gates; eager-load to avoid N+1; mass assignment guarded; queues for slow work; `config()` not `env()` outside config files; never commit `.env`.
Skills to use: laravel-core, laravel-eloquent, laravel-api-auth, laravel-testing.
