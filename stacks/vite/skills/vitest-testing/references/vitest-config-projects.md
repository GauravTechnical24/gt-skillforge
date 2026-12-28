# Vitest configuration, projects, environments and coverage
Read when: setting up Vitest in a Vite project/monorepo, choosing environments (node/jsdom/happy-dom/browser), splitting unit vs integration projects, configuring coverage, or fixing config/alias issues.
Targets: Vitest 4.x on Vite 8 (verify the compatibility table at vitest.dev and `npm view vitest version`). Browser-mode provider package names changed across versions: verify.

## Install and minimal config
```bash
npm i -D vitest @vitest/coverage-v8 jsdom
```
```ts
// vitest.config.ts  (or add `test` to vite.config.ts with /// <reference types="vitest/config" />)
import { defineConfig, mergeConfig } from "vitest/config";
import viteConfig from "./vite.config";

export default mergeConfig(viteConfig, defineConfig({
  test: {
    environment: "node",                       // default; override per project/file
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    setupFiles: ["./test/setup.ts"],
    globals: false,
    restoreMocks: true, unstubGlobals: true, unstubEnvs: true,
    testTimeout: 10_000,
    coverage: { provider: "v8", include: ["src/**"], exclude: ["**/*.d.ts", "**/*.test.*", "src/**/index.ts"], reporter: ["text-summary", "lcov"],
                thresholds: { statements: 80, branches: 70, functions: 80, lines: 80 } },
  },
}));
```
Same Vite config means same aliases, plugins (React, Tailwind) and `define`s: reuse via `mergeConfig`; don't duplicate aliases. If your Vite config is a function, call it or use `defineConfig(configEnv => mergeConfig(viteConfig(configEnv), {...}))`.

## Projects (workspace)
```ts
export default defineConfig({
  test: {
    projects: [
      { extends: true, test: { name: "unit", environment: "node", include: ["src/**/*.unit.test.ts"] } },
      { extends: true, test: { name: "dom", environment: "jsdom", include: ["src/**/*.test.tsx"], setupFiles: ["./test/dom-setup.ts"] } },
      { extends: true, test: { name: "integration", environment: "node", include: ["test/integration/**/*.test.ts"], globalSetup: ["./test/db-global-setup.ts"], pool: "forks", fileParallelism: false } },
      { extends: true, test: { name: "browser", include: ["src/**/*.browser.test.tsx"], browser: { enabled: true, provider: playwright(), instances: [{ browser: "chromium" }] } } },
    ],
  },
});
```
`extends: true` inherits root config. Run `vitest --project unit`. Monorepo: `projects: ["packages/*"]` globs per-package configs. (Older versions used `vitest.workspace.ts`: verify for your version.)

## Environments
| Env | Use | Notes |
|---|---|---|
| `node` | pure logic, servers | fastest |
| `jsdom` | DOM/React component tests | most compatible; lacks layout |
| `happy-dom` | faster DOM | fewer APIs; occasional gaps |
| browser mode | real layout, events, CSS, a11y tree | needs provider (Playwright/WebdriverIO), slower |
Per-file override: `// @vitest-environment jsdom` first line. `environmentOptions: { jsdom: { url: "http://localhost:3000" } }` for URL-dependent code.

## Setup files and globals
`setupFiles` run before each test file (jest-dom matchers, MSW server lifecycle, `afterEach(cleanup)`); `globalSetup` runs once (start DB container, run migrations; return teardown). Keep per-test isolation: transactions rolled back or schema per worker (`VITEST_POOL_ID`/`process.env.VITEST_WORKER_ID`).

## Pools and parallelism
`pool: "forks"` (default in recent versions: verify) isolates via child processes (safe for native modules); `"threads"` is faster for pure JS; `fileParallelism: false` for DB-sharing suites; `maxWorkers`/`minWorkers`; `isolate: false` speeds up when tests are clean (risky). Use `test.sequence.shuffle` occasionally to find order dependence.

## Coverage
v8 provider (fast, AST-remapped; default recommendation) or istanbul (more precise branches, slower). `all`-style inclusion of untested files via `coverage.include`. Thresholds in CI, `--coverage.reporter=lcov` to upload. Exclude generated code, types, stories, barrel files. Review the report for branches, not just lines. Per-file thresholds (`perFile: true`) sparingly.

## Type checking
`vitest typecheck` (`test.typecheck.enabled`) runs `*.test-d.ts` with `expectTypeOf`; separate `tsc --noEmit` for the app.

## Useful options
| Option | Purpose |
|---|---|
| `alias` | extra aliases (e.g. mock `server-only`) |
| `deps.optimizer` / `server.deps.inline` | transform ESM-only deps that fail to load in Node |
| `css: { modules: { classNameStrategy: "non-scoped" } }` | stable class names in tests |
| `snapshotFormat`, `resolveSnapshotPath` | snapshot layout |
| `reporters: ["default", "junit"]`, `outputFile` | CI reports |
| `retry` | only with a tracking ticket |
| `bail` | stop early in CI on first failures |
| `watch: false` / `vitest run` | CI |
| `--changed` / `related` | run tests affected by changes |
| `--shard=1/3` | CI sharding |
| `--ui`, `--inspect-brk` | debugging |

## Debugging
VS Code Vitest extension; `vitest --inspect-brk --no-file-parallelism --pool=forks`; `DEBUG=vite-node:*` for module resolution; `vitest --reporter=verbose`; `console.log` is grouped per test file.

## Version coupling
Vitest embeds Vite: keep `vite` and `vitest` majors compatible (Vitest 4 for Vite 8: verify). Plugins in test (React, Tailwind) must support the Vite major. If CJS-only plugins misbehave in config loading, import the ESM entry.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `document is not defined` | node env | jsdom or per-file directive |
| Alias import fails in tests | separate config | `mergeConfig(viteConfig, ...)` |
| Tests pass alone, fail together | shared state/DB | isolate, `fileParallelism: false`, transactions |
| ESM dep "Unexpected token export" | not transformed | `server.deps.inline: [/dep/]` |
| Coverage 0% for files | not imported/`include` wrong | set `coverage.include` |
| Slow startup | heavy setup in every file | move to `globalSetup`; lighter env |
| Browser mode provider error | wrong package/version | follow current Vitest docs |

## Checklist
- [ ] Config merged with Vite config; projects separate unit/dom/integration/browser
- [ ] Right environment per project; setup and global setup scoped
- [ ] Coverage thresholds + reports in CI; sharding for large suites
- [ ] Vite/Vitest majors aligned; type tests where public types matter
