# ESLint flat config, formatting, git hooks and JS project hygiene
Read when: setting up or migrating linting/formatting, adding git hooks, or standardising scripts and editor config in a JS/TS repo.
Targets: ESLint 9+/flat config `eslint.config.js` (verify latest major with `npm view eslint version`), typescript-eslint v8+, Prettier 3 (or Biome / oxlint alternatives: verify versions).

## Tool choice
| Option | Pick when |
|---|---|
| ESLint + Prettier | default; biggest plugin ecosystem (react-hooks, jsx-a11y, import, testing-library) |
| Biome (lint+format in one binary) | speed, simple config; fewer plugins/rules |
| oxlint (+ ESLint for gaps) | very large repos; run before ESLint |
Don't run two formatters. Lint finds bugs; the formatter owns style (disable stylistic ESLint rules with `eslint-config-prettier`).

## Flat config
```js
// eslint.config.js
import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";
import jsxA11y from "eslint-plugin-jsx-a11y";
import prettier from "eslint-config-prettier";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  globalIgnores(["dist", "coverage", ".next", "**/*.generated.*"]),
  js.configs.recommended,
  tseslint.configs.recommendedTypeChecked,
  { languageOptions: { parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } } },
  { files: ["src/**/*.{ts,tsx}"], languageOptions: { globals: globals.browser },
    plugins: { "react-hooks": reactHooks, "jsx-a11y": jsxA11y },
    rules: {
      ...reactHooks.configs.recommended.rules,       // plugin export shape varies by version: verify
      ...jsxA11y.flatConfigs.recommended.rules,
      "no-console": ["warn", { allow: ["warn", "error"] }],
      "@typescript-eslint/no-floating-promises": "error",
      "@typescript-eslint/consistent-type-imports": "error",
      eqeqeq: ["error", "always"], "no-var": "error", "prefer-const": "error",
    } },
  { files: ["**/*.{test,spec}.{ts,tsx}"], rules: { "@typescript-eslint/no-explicit-any": "off" } },
  { files: ["*.config.{js,ts}", "scripts/**"], languageOptions: { globals: globals.node } },
  prettier,
]);
```
`defineConfig`/`globalIgnores` exist in recent ESLint (verify for your version; otherwise export an array and use `ignores`). Plain JS projects: drop typescript-eslint. Type-aware rules (`projectService`) are slower: run on CI and pre-push, keep editor responsive.

Valuable rules: `no-floating-promises`, `no-misused-promises`, `await-thenable`, `no-unused-vars` (with `_` ignore pattern), `no-shadow`, `no-restricted-imports` (ban deep internals, moment/lodash full), `import/no-cycle`, `no-restricted-syntax` (project policies), `eslint-comments/require-description` for disables. Ratchet new rules: enable as `warn`, fix, then `error`; use `eslint --max-warnings 0` in CI.

## Formatter
```json
// .prettierrc
{ "singleQuote": false, "semi": true, "trailingComma": "all", "printWidth": 100, "plugins": ["prettier-plugin-tailwindcss"] }
```
`.prettierignore` for generated files, lockfiles. `.editorconfig` for indent/EOL/charset; `.gitattributes` `* text=auto eol=lf`.

## Scripts (package.json)
```json
"scripts": {
  "dev": "vite", "build": "tsc -b && vite build", "preview": "vite preview",
  "lint": "eslint .", "lint:fix": "eslint . --fix", "format": "prettier --write .", "format:check": "prettier --check .",
  "typecheck": "tsc --noEmit", "test": "vitest run", "test:e2e": "playwright test",
  "check": "npm run lint && npm run typecheck && npm test"
}
```
Same commands locally and in CI; `check` is the pre-PR gate.

## Git hooks
```json
// package.json
"lint-staged": { "*.{ts,tsx,js}": ["eslint --fix", "prettier --write"], "*.{json,md,css}": "prettier --write" }
```
Install `husky` (`npx husky init`, hook `npx lint-staged`) or `simple-git-hooks`/lefthook. Keep hooks fast (< 10 s, staged files only); CI is the enforcement point (hooks can be skipped). Commit messages: `commitlint` only if releases are automated from them.

## Dependency hygiene
- Commit lockfile; `npm ci` in CI; `engines` + `.nvmrc`; `"packageManager": "npm@x.y.z"` or pnpm via Corepack (verify Corepack status in your Node version).
- Renovate/Dependabot with grouped minor/patch PRs and weekly cadence; run full CI on bumps; review changelogs for majors.
- `npm outdated`, `npx knip` (unused files/exports/deps), `npx depcheck`; `npm ls <pkg>` to find duplicates; avoid deps for trivial functions.
- Supply chain: `npm audit --omit=dev`, `--ignore-scripts` in CI installs where possible, review new packages (maintainers, downloads, install scripts), lockfile-lint, enable provenance and 2FA for publishing, pin GitHub Actions by SHA.

## Editor/AI-agent friendliness
`.editorconfig`, `tsconfig` strict, scripts documented in README, `AGENTS.md`/CLAUDE.md listing commands; ignore files (`.eslintignore` replaced by `globalIgnores`) so tools skip build output.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| ESLint ignores files | flat config `files` globs/ignores | check `npx eslint --debug` / `--print-config file` |
| Rules fight formatter | stylistic rules enabled | `eslint-config-prettier` last |
| Slow lint | type-aware rules on everything | scope `files`, use project service, cache (`--cache`) |
| Plugin incompatible with flat config | legacy plugin | `FlatCompat` bridge or alternative (verify) |
| Hooks bypassed | `--no-verify` | CI gate |
| Different results CI vs local | version drift | pin versions, Node via `.nvmrc` |

## Checklist
- [ ] One linter config, one formatter, scripts identical locally/CI
- [ ] `no-floating-promises` and import rules on
- [ ] Lockfile, engines, update bot, audit in CI
- [ ] Hooks fast; CI authoritative
