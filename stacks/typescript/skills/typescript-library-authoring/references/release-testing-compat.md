# Testing, versioning and releasing a TypeScript library
Read when: setting up tests for a library (runtime + types), semver rules for types, Changesets/release-please workflows, deprecations, and CI publishing with provenance.
Targets: Vitest 4.x, Changesets, GitHub Actions, npm provenance. Verify action/tool versions before pinning.

## Test layers
| Layer | Tool | Purpose |
|---|---|---|
| Unit | Vitest (`node` env) | behaviour |
| Type tests | `expectTypeOf` in `*.test-d.ts` + `vitest typecheck`, or `tsd` | inference and error cases |
| Packaging | publint + attw + consumer fixtures | exports/types resolution |
| Compat matrix | CI jobs: Node 20.19/22/24/26, TS min/latest | runtime & type floors |
| Bundle size | `size-limit` / `bundlejs` | regressions |
```ts
// src/pick.test-d.ts
import { expectTypeOf, test } from "vitest";
import { pick } from "./pick";
test("pick infers keys", () => {
  expectTypeOf(pick({ a: 1, b: "x" }, "a")).toEqualTypeOf<{ a: number }>();
  // @ts-expect-error unknown key must fail
  pick({ a: 1 }, "z");
});
```
```ts
// vitest.config.ts
export default defineConfig({ test: { typecheck: { enabled: true, include: ["src/**/*.test-d.ts"] } } });
```

## Consumer fixture test
`fixtures/esm-nodenext`, `fixtures/bundler-vite`, `fixtures/cjs`: each has `package.json` depending on `file:../../acme-kit.tgz`, a tiny script and `tsc --noEmit`. CI packs once (`npm pack`), installs into each, runs `node` and `tsc`.

## What counts as breaking (SemVer for types)
| Change | Level |
|---|---|
| Remove/rename export, change runtime behaviour contract | major |
| Narrow a parameter type, widen a return type | major |
| Add required property/parameter, make optional required | major |
| Add optional parameter/property, new export | minor |
| Change generic constraint/default/inference results consumers rely on | major (or minor with note: be conservative) |
| Raise Node/TS floor | major |
| Docs, internal refactor, perf | patch |
Deprecate first (`/** @deprecated use x */`), keep for >= 1 minor, remove in the next major.

## Changesets flow
```bash
npm i -D @changesets/cli && npx changeset init
npx changeset              # per PR: choose bump + write summary
```
```yaml
# .github/workflows/release.yml
name: release
on: { push: { branches: [main] } }
permissions: { contents: write, pull-requests: write, id-token: write }
concurrency: ${{ github.workflow }}-${{ github.ref }}
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 24, cache: npm, registry-url: "https://registry.npmjs.org" }
      - run: npm ci && npm run check && npm run build
      - uses: changesets/action@v1
        with: { publish: npx changeset publish, version: npx changeset version }
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NPM_TOKEN: ${{ secrets.NPM_TOKEN }}
          NPM_CONFIG_PROVENANCE: "true"
```
Alternatives: release-please (Conventional Commits -> release PR), semantic-release (fully automatic). Pre-releases: `changeset pre enter next`. Verify npm "trusted publishing" (OIDC, no long-lived token) availability in current npm docs and prefer it.

## Provenance and security
`publishConfig.provenance: true`, `id-token: write`, 2FA enforced on the org, tokens granular and package-scoped, pin third-party actions to SHAs, `npm audit signatures` in consumers' CI, SBOM (`npm sbom`) if required. Never publish from a dirty tree; `prepublishOnly` runs checks.

## Docs and changelog
README quick start in TS and JS, supported Node/TS versions table, migration guides per major (`docs/migrating-v2.md`), generated API docs (TypeDoc: check TS 7 support: verify) or hand-written reference. CHANGELOG generated from changesets.

## Maintenance policy
State supported majors and Node lines; backport security fixes only; drop Node versions at their EOL in a major; triage issues with reproduction templates; Renovate for devDeps; run `npm outdated` monthly; lockfile committed for the repo (not published).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Published without `dist` | build skipped / `files` wrong | `prepublishOnly`, `npm pack --dry-run` |
| Types break users on minor release | inference change | type tests + consumer fixtures; treat as major |
| Release PR never opens | no changesets in merged PRs | enforce `changeset status` in CI |
| `ENEEDAUTH`/403 on publish | token scope/2FA | granular automation token / OIDC |
| Version bumped but tag missing | manual publish | publish only from CI |
| Old Node users broken | syntax above floor | test the matrix, set `engines` |

## Checklist
- [ ] Runtime + type tests + packaging checks in CI
- [ ] Node/TS matrix covers declared floors
- [ ] Changesets (or equivalent) enforced; deprecations before removal
- [ ] CI-only publish with provenance and 2FA
- [ ] Migration guide for each major
