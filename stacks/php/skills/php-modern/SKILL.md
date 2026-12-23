---
name: php-modern
description: Use when writing PHP 8.4/8.5/8.6: strict types, enums, readonly, property hooks, pipe operator, partial function application, errors, PDO, namespaces/PSR and Composer.
---
# Modern PHP

## Versions
PHP 8.6.0 (2026-11-19) is current (partial function application, a `Time\Duration` class, a polling API, `clamp()`). PHP 8.5 (2025-11-20) added the pipe operator and a URI extension; 8.4 added property hooks and asymmetric visibility. Each branch gets two years of active support plus two of security fixes (8.5 active to end of 2027, 8.6 to end of 2028). Use the version in `composer.json` (`require.php`) and CI; do not use a feature newer than the lowest supported version.

## Defaults
- `declare(strict_types=1);` in every file. Namespaces + PSR-4 autoloading via Composer; PSR-12 style (enforce with PHP-CS-Fixer or Pint). One class per file.
- Type everything: parameter, return, property types; union/intersection types; `?T`/`T|null`; `never`, `void`, `static`; `mixed` only when truly needed.
- **Enums** (backed enums with `from`/`tryFrom`) instead of constants/magic strings. **`readonly` classes/properties** and value objects for immutable data; constructor property promotion. Property hooks and asymmetric visibility (8.4+) replace getter/setter boilerplate when the minimum version allows.
- `match` (exhaustive, strict) instead of `switch`; null-safe `?->`; named arguments for clarity; first-class callables `strlen(...)`; `array_map`/`array_filter` or loops, whichever is clearer.
- Pipe operator (8.5): `$x |> trim(...) |> strtoupper(...)` for readable pipelines where it fits the minimum version.
- Exceptions: throw specific exceptions, catch narrowly, no `@` error suppression; set a global handler; never display errors in production (`display_errors=0`, log instead).

## Security essentials
- Database: **PDO with prepared statements** (`ATTR_EMULATE_PREPARES=false`, `ERRMODE_EXCEPTION`); never interpolate input into SQL.
- Output: escape for context (`htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')`); templating engines with auto-escape (Twig/Blade).
- Passwords: `password_hash(PASSWORD_ARGON2ID or DEFAULT)`/`password_verify`; never md5/sha1.
- Never `unserialize()` untrusted data (use JSON); no `eval`, no `extract()` on input; `include` paths never from user input; validate uploads (type by content, size, random names, outside web root).
- Randomness: `random_bytes`/`random_int`, not `rand`/`mt_rand`, for tokens. CSRF tokens on state-changing forms. Session: `session.cookie_httponly/secure/samesite`.
- Compare secrets with `hash_equals`.

## Composer
`composer require vendor/pkg` (no version guessing), commit `composer.lock` for applications, `composer validate --strict`, `composer audit` in CI, `composer install --no-dev --optimize-autoloader` in production. Constrain PHP and extensions in `require`/`config.platform`.

## Performance
OPcache enabled (and JIT only if measured), preloading only when justified; avoid N+1 queries; generators for large datasets; profile with Xdebug/Blackfire/SPX. Don't micro-optimize before measuring.

## Structure
Domain logic in plain classes (services, value objects); framework/glue at the edges; dependency injection via constructors (PSR-11 container); PSR-3 logging, PSR-7/15/17 for HTTP.

## Done
PHPStan/Psalm level agreed by the team passes · style check clean · tests green · `composer audit` clean.
