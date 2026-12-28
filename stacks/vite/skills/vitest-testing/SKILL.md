---
name: vitest-testing
description: Use to configure and write Vitest 4 tests in Vite projects: merged config, projects (unit/jsdom/browser), setup files, coverage, mocking with vi, fake timers, MSW and CI sharding.
---

# Vitest

## Quick rules
- Keep Vitest and Vite majors aligned (Vitest 4 for Vite 8: verify the compatibility table); reuse the Vite config with `mergeConfig(viteConfig, defineConfig({ test }))` so aliases and plugins match.
- Split concerns with `test.projects` (`extends: true`): `unit` (node), `dom` (jsdom), `integration` (node, DB, `fileParallelism: false`), `browser` (real browser for layout/focus/events). Override per file with `// @vitest-environment`.
- `globals: false` with explicit imports; config `restoreMocks`, `unstubGlobals`, `unstubEnvs`; `setupFiles` for matchers/MSW/cleanup; `globalSetup` for containers and migrations.
- Mock boundaries only (network via MSW with `onUnhandledRequest: "error"`, clock, randomness, third-party SDKs); prefer dependency injection over `vi.mock`; shared mock values via `vi.hoisted`; partial mocks via `vi.importActual`.
- Time: `vi.useFakeTimers()` + `vi.setSystemTime()`, `advanceTimersByTimeAsync`, restore in `afterEach`.
- Await every promise assertion (`rejects`, `resolves`, `vi.waitFor`, `expect.poll`); cover error, cancellation and retry paths.
- Table tests with `it.each`; factories with seeded data; one behaviour per test; no logic in tests.
- Snapshots: inline and small only; use property matchers for volatile values.
- Coverage: v8 provider, `coverage.include`, thresholds enforced in CI on changed code; exclude generated/type/story files.
- Type tests (`expectTypeOf`, `*.test-d.ts`, `vitest typecheck`) for public types.
- CI: `vitest run`, `--shard=i/n`, JUnit/lcov reports, `--changed` locally; `retry` only with a tracking ticket; shuffle occasionally to find order dependence.
- DB tests: real database, transaction rollback or schema per worker (`VITEST_WORKER_ID`); never mock the driver and call it integration.
- ESM-only dependency failing to load: `server.deps.inline`; native modules: `pool: "forks"`.

## Layer table
| Need | Project |
|---|---|
| Pure functions, servers | node |
| React/DOM behaviour | jsdom + Testing Library |
| Real layout, focus order, CSS | browser mode |
| DB/API integration | node + global setup |

## References
| File | Read when |
|---|---|
| `references/vitest-config-projects.md` | config, projects/workspace, environments, pools, coverage, options, debugging |
| `references/vitest-mocking-patterns.md` | `vi.mock/spyOn/hoisted`, timers, async/error assertions, table tests, snapshots |
