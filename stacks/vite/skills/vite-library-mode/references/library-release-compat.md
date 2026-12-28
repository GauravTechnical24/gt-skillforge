# Releasing and supporting a Vite-built library
Read when: versioning/publishing a library built with Vite, supporting multiple React/Vite/Node versions, testing consumers, documenting, or planning deprecations.
Targets: npm provenance, Changesets/release-please, GitHub Actions; Vite 8 with Node 20.19+/22.12+/24/26. Verify action and tool versions before pinning.

## Support matrix (decide and document)
| Dimension | Typical policy |
|---|---|
| Node (for tooling/SSR imports) | active + maintenance LTS lines (22/24/26); drop at EOL in a major |
| React peers | `^18 \|\| ^19` while feasible; test both |
| Bundlers consuming the package | Vite, webpack 5, esbuild, Next.js (SSR + RSC `"use client"` directives) |
| TypeScript | minimum version declared; test min and latest |
| Browsers | via consumers; avoid syntax above your documented target (set `build.target` for lib output) |
RSC/Next consumers: components with state/effects need `"use client"` at the top of the entry **in the emitted file**; bundlers may strip directives: use a banner plugin or per-entry preserved modules (verify with your toolchain; Rolldown `output.banner` per chunk).

## Consumer test fixtures
```
fixtures/
  vite-react18/   vite-react19/   next-app/   node-ssr/   cjs-require/
```
CI: `npm pack` once; each fixture installs the tarball, builds, and runs a smoke script/Playwright test; Node SSR fixture imports the package and renders to string. Fails fast on missing exports, wrong types, duplicate React and SSR `window` usage.

## Versioning and release
```bash
npx changeset                 # PR author records bump + notes
npx changeset version         # CI: bump + changelog in release PR
npx changeset publish         # CI on merge: publish (provenance)
```
SemVer: removal/rename of exports, CSS variable renames, peer range narrowing, Node floor bump, changed default behaviour = major. Additive exports/props = minor. Pre-release channels via dist-tags (`next`, `beta`). Keep a `CHANGELOG.md` generated from changesets.
```yaml
# publish job essentials
permissions: { contents: write, pull-requests: write, id-token: write }
steps:
  - uses: actions/checkout@v4
  - uses: actions/setup-node@v4
    with: { node-version: 24, cache: npm, registry-url: "https://registry.npmjs.org" }
  - run: npm ci && npm run lint && npm test && npm run build && npm run check
  - uses: changesets/action@v1
    with: { publish: npx changeset publish }
    env: { GITHUB_TOKEN: "${{ secrets.GITHUB_TOKEN }}", NPM_TOKEN: "${{ secrets.NPM_TOKEN }}", NPM_CONFIG_PROVENANCE: "true" }
```
Prefer npm trusted publishing (OIDC) where available (verify current npm docs); 2FA on accounts; scoped granular tokens; publish only from CI.

## Documentation
Storybook (or Ladle/VitePress) as living docs and visual test harness; README: install, peer deps, usage (ESM, SSR/Next notes), styling/theming, browser/Node support, accessibility statement; migration guides per major; per-component API tables from TSDoc (`react-docgen-typescript`/Storybook autodocs).

## Deprecation and compatibility discipline
Mark with `@deprecated` JSDoc + runtime `console.warn` once in dev only (`process.env.NODE_ENV !== "production"` guards are tree-shaken); keep deprecated APIs for >= 1 minor/6 months; codemods (`jscodeshift`) for large renames; changelog highlights breaking changes first.

## Performance budgets
`size-limit` per entry with `@size-limit/preset-small-lib`; track gzip/brotli; fail PRs adding > N%; test tree-shaking in CI with a fixture app importing a single component; avoid heavy deps (date libs, icon sets) in core entry.

## Security and supply chain
Minimal dependencies; `npm audit`; lockfile for the repo (not published); no `postinstall`; provenance; SBOM optional; review transitive licenses (`license-checker`); security policy and contact; respond to advisories with patch releases for supported majors.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Next.js consumers get "useState only works in Client Components" | `"use client"` stripped from output | preserve directive via banner/plugin per client entry |
| Works in Vite, fails in webpack 5 | `exports` conditions/extension | test fixtures, add `default` condition, `.js` extensions |
| Broken after peer bump | peer range too wide/narrow | test both ends of range |
| Release published without build | missing prepublish gate | `prepublishOnly` + CI-only publish |
| Users stuck on old API | no deprecation window | deprecation policy + codemod |
| Bundle bloat reports | accidental dependency in entry | `size-limit` + analyzer |

## Checklist
- [ ] Declared support matrix; CI covers min/max for React, Node, TS
- [ ] Packed-tarball fixtures (Vite, Next, SSR, CJS) green
- [ ] Changesets + provenance publish from CI only
- [ ] Docs/Storybook, migration guides, deprecation policy
- [ ] Size budgets and tree-shaking test enforced
