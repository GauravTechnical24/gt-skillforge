---
name: js-tooling
description: Use for JavaScript project tooling: ESLint flat config, Prettier or Biome, git hooks, npm scripts, dependency hygiene, and authoring or publishing npm packages with exports and provenance.
---

# JavaScript tooling and publishing

## Quick rules
- One linter config (ESLint flat `eslint.config.js`), one formatter (Prettier or Biome, never two); stylistic ESLint rules disabled via `eslint-config-prettier`.
- Must-have rules: `no-floating-promises`, `no-misused-promises`, `eqeqeq`, `prefer-const`, import cycle detection, restricted imports for banned or heavy packages.
- Introduce new rules as `warn`, fix, then `error`; CI runs `eslint --max-warnings 0`; use `--cache`.
- Type-aware linting via `projectService`; scope heavy rules to source files.
- Same scripts locally and in CI: `lint`, `typecheck`, `test`, `build`, `check` (all gates).
- Git hooks (husky/lefthook + lint-staged) stay under 10 s on staged files; CI is the authority.
- Commit the lockfile; `npm ci` in CI; pin Node via `.nvmrc` and `engines`; update bot (Renovate/Dependabot) with grouped minor/patch updates.
- Audit: `npm audit --omit=dev`, review new packages (maintainers, install scripts), prefer `--ignore-scripts` in CI where feasible, pin CI actions by SHA, find dead code with knip.
- Libraries: `exports` map is the API; `types` condition first; `files` allowlist; `sideEffects` accurate; ESM-first.
- Before publishing: `npm pack --dry-run`, `publint`, `@arethetypeswrong/cli`, install the tarball in a fresh project.
- Releases: Changesets (or release-please), SemVer where types count as API, prereleases on a dist-tag, `npm deprecate` instead of unpublish.
- Publish from CI with provenance (`id-token: write`), 2FA, granular tokens; no laptop publishes.
- No `postinstall` scripts in your own packages.
- Verify tool majors with `npm view <pkg> version` before copying config from older posts.

## Decision table
| Need | Pick |
|---|---|
| Rich plugin ecosystem | ESLint + Prettier |
| Speed, minimal config | Biome (accept fewer rules) |
| TS library build | tsdown/tsup or tsc; Vite library mode for UI libs |
| Multi-package versions | Changesets |

## References
| File | Read when |
|---|---|
| `references/eslint-formatting-hooks.md` | ESLint flat config, Prettier, scripts, hooks, dependency hygiene |
| `references/package-publishing.md` | package.json exports/bin/files, build tools, validation, versioning, CI publish |
