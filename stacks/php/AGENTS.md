# AGENTS.md (PHP)
Stack: PHP 8.5 or 8.6 · Composer · PHPStan/Psalm · PHPUnit or Pest
Commands: `composer validate` · `vendor/bin/phpstan analyse` · `vendor/bin/phpunit`
Rules: `declare(strict_types=1)`; typed properties and return types; PDO prepared statements only; never `unserialize()` untrusted data; escape output for its context; commit `composer.lock` for apps.
Skills to use: php-modern, php-quality-testing.
