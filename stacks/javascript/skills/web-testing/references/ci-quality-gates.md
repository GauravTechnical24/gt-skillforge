# Test strategy and CI quality gates for web projects
Read when: deciding what to test where, building a CI pipeline for lint/type/unit/e2e, handling flaky tests, or setting coverage and release gates.
Targets: GitHub Actions syntax (adapt to your CI); Node 22/24/26; Vitest + Playwright.

## Test pyramid (web)
| Layer | Tool | Share | Speed | Covers |
|---|---|---|---|---|
| Static | TypeScript, ESLint, Stylelint | always | secs | typos, types, a11y lint |
| Unit | Vitest | many | ms | pure logic, utils, reducers, validators |
| Component | Vitest + Testing Library (jsdom or browser mode) | many | ms-s | UI behaviour, states, a11y roles |
| Integration | Vitest/supertest + real DB container, MSW | some | s | API + data, module wiring |
| Contract | OpenAPI/schema validation, Pact (optional) | per API | s | client/server agreement |
| E2E | Playwright | few, critical | 10s of s | real browser journeys |
| Non-functional | Lighthouse CI, axe, load tests (k6) | targeted | min | perf/a11y budgets |
Bug fix = regression test first (red), then fix. Delete tests that can't fail.

## GitHub Actions pipeline
```yaml
name: ci
on: { pull_request: {}, push: { branches: [main] } }
concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: true }
permissions: { contents: read }
jobs:
  verify:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4          # pin to current major or commit SHA (verify latest)
      - uses: actions/setup-node@v4
        with: { node-version-file: .nvmrc, cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npx tsc --noEmit
      - run: npx vitest run --coverage
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with: { name: dist, path: dist }
  e2e:
    needs: verify
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy: { fail-fast: false, matrix: { shard: [1, 2, 3] } }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version-file: .nvmrc, cache: npm }
      - run: npm ci
      - run: npx playwright install --with-deps chromium webkit
      - run: npx playwright test --shard=${{ matrix.shard }}/3
      - if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v4
        with: { name: pw-report-${{ matrix.shard }}, path: playwright-report, retention-days: 7 }
```
Action major versions move: verify current tags; pin third-party actions to a commit SHA. Least-privilege `permissions`; never echo secrets; use environment-scoped secrets for E2E accounts; don't run untrusted PR code with secrets (`pull_request_target` caution).

## Gates
| Gate | Rule |
|---|---|
| Lint/type | zero errors; warnings capped or ratcheted |
| Unit/component | all pass; coverage thresholds on changed lines (e.g. Codecov patch >= 80%) |
| E2E | critical journeys green; retries <= 2, flaky list tracked |
| Bundle | size-limit per route; fail on +X% |
| Performance | Lighthouse CI assertions (LCP/CLS/TBT) on key pages |
| Security | `npm audit --omit=dev --audit-level=high`, secret scanning, dependency review, lockfile changes reviewed |
| Accessibility | axe violations = 0 on key pages |
Required status checks on the protected branch; merge queue for busy repos.

## Flaky test policy
1. Reproduce (`--repeat-each=20`, `--workers=1` vs parallel, CPU throttle).
2. Classify: timing (missing await/assert), data collision, order dependence, external service, animation.
3. Fix cause; quarantine with `test.fixme` + ticket and a deadline; never blanket-increase retries/timeouts.
4. Track flake rate from CI reports; alert if > 1%.

## Test data and environments
Ephemeral DB per run (Testcontainers/service containers), migrations applied, seed minimal fixtures; per-test unique IDs; freeze time and locale/timezone (`TZ=UTC`); disable third-party calls; preview environment per PR for E2E when feasible; separate staging smoke test after deploy (read-only, few checks).

## Speed
Cache npm and Playwright browsers; shard E2E; run unit tests with `--changed`/`related` locally; skip E2E for docs-only changes (`paths-ignore`); keep unit suite < 2 min.

## Reporting
JUnit/HTML reports as artifacts; PR comment with coverage and bundle diff; link traces for failures.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| CI green, prod broken | e2e on dev server / mocks everywhere | test built app, real integration path |
| Cache never hits | lockfile not committed or wrong key | commit lockfile; `cache: npm` |
| Matrix job missing report | `if: success()` default | `if: ${{ !cancelled() }}` for artifacts |
| Random order failures | shared state | isolate, `--sequence.shuffle` to find |
| Timeouts only on CI | slower runners | optimize, don't just raise timeouts; set `timeout-minutes` |

## Checklist
- [ ] Required checks: lint, types, unit, build, e2e on protected branch
- [ ] Reports/traces archived; flake list maintained
- [ ] Ephemeral deterministic test data; UTC time
- [ ] Security and bundle/perf gates present
- [ ] Action versions verified/pinned
