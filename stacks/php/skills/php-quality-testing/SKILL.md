---
name: php-quality-testing
description: Use when setting up or fixing PHP quality gates and tests: PHPUnit, Pest, PHPStan/Psalm levels, Rector, PHP-CS-Fixer/Pint, mocking, coverage and CI.
---
# PHP quality and testing

## Static analysis
- **PHPStan** (or Psalm): start at the highest level the codebase can pass, commit a baseline for legacy errors (`--generate-baseline`) and ratchet up; run in CI. Extensions for the framework (Larastan for Laravel, phpstan-symfony, phpstan-doctrine).
- **Rector** for automated upgrades (`withPhpSets()`, `withPreparedSets(deadCode: true, typeDeclarations: true)`): run on a branch, review the diff, run tests.
- **Formatting**: PHP-CS-Fixer or Laravel Pint with a committed config; check mode in CI (`--test`/`--dry-run`).

## Tests
Use what the project uses: **PHPUnit** (attributes `#[Test]`, `#[DataProvider]`) or **Pest** (expressive, built on PHPUnit).
```php
it('applies the discount', function () {
    expect((new PriceCalculator())->apply(100, 10))->toBe(90.0);
})->with([[0, 10, 0.0], [50, 20, 40.0]]);
```
```php
final class PriceCalculatorTest extends TestCase {
    #[DataProvider('cases')]
    public function testAppliesDiscount(float $in, float $pct, float $out): void {
        $this->assertSame($out, (new PriceCalculator())->apply($in, $pct));
    }
    public static function cases(): iterable { yield 'ten percent' => [100, 10, 90.0]; }
}
```
- Test behavior via public APIs; one concept per test; descriptive names; data providers instead of loops; `expectException` for failures.
- Mocks: PHPUnit mocks or Mockery at boundaries (HTTP clients, clocks, mailers); prefer in-memory fakes. Inject a clock (PSR-20 `ClockInterface`) instead of `new DateTime()`.
- Database tests: real engine in a container or the framework's `RefreshDatabase`/transactions; avoid sharing state between tests; seed minimal data with factories.
- Strict settings in `phpunit.xml`: `failOnWarning`, `failOnRisky`, `failOnDeprecation`, `beStrictAboutOutputDuringTests`, `cacheDirectory`, random order (`executionOrder="random"`).
- Coverage: Xdebug or PCOV (`--coverage-text`); floor on changed code, not 100%. Mutation testing with Infection on core domain logic.

## CI order
`composer validate --strict` -> `composer audit` -> style check -> PHPStan -> tests (matrix: lowest and highest supported PHP, `--prefer-lowest` run for libraries) -> coverage upload.

## Rules
Bug fix = failing test first · no network/real time/random in unit tests · don't lower the PHPStan level or grow the baseline to pass · run narrow first: `vendor/bin/phpunit --filter PriceCalculatorTest` or `vendor/bin/pest --filter "applies the discount"`.
