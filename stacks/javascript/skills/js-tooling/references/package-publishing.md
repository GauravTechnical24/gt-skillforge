# Authoring and publishing npm packages (JavaScript)
Read when: creating a reusable library or CLI, configuring `package.json` exports/bin/files, bundling, versioning, provenance, or monorepo release flow.
Targets: npm 10/11 (Node 22-26), ESM-first packages. Check tool versions with `npm view <pkg> version` (verify): tsdown/tsup/Vite library mode, changesets, publint.

## package.json skeleton
```json
{
  "name": "@acme/date-utils",
  "version": "1.0.0",
  "description": "…",
  "license": "MIT",
  "type": "module",
  "exports": {
    ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js", "default": "./dist/index.js" },
    "./package.json": "./package.json"
  },
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "files": ["dist", "README.md", "LICENSE"],
  "sideEffects": false,
  "engines": { "node": ">=20.19" },
  "publishConfig": { "access": "public", "provenance": true },
  "repository": { "type": "git", "url": "git+https://github.com/acme/date-utils.git" },
  "scripts": { "build": "tsdown", "prepublishOnly": "npm run check && npm run build" }
}
```
- `exports` is the public API: anything not listed is private. Subpaths: `"./locale/*": "./dist/locale/*.js"`.
- `files` allowlist (or `.npmignore`); verify with `npm pack --dry-run` (no tests, `.env`, source maps unless wanted).
- Peer dependencies for frameworks (`react`), `dependencies` only for runtime needs, `devDependencies` for tooling; mark optional peers with `peerDependenciesMeta`.
- CLI: `"bin": { "acme": "./dist/cli.js" }` with `#!/usr/bin/env node` first line, `chmod +x` via build; use `util.parseArgs` or a small parser; exit codes meaningful.

## Build choices
| Tool | Use |
|---|---|
| none (plain ESM JS + JSDoc types) | small libs: ship source, generate `.d.ts` with `tsc --allowJs --declaration --emitDeclarationOnly` |
| tsdown / tsup / unbuild | TS libs: ESM (+ CJS) + `.d.ts` |
| Vite library mode | UI component libs |
| `tsc` only | simplest TS, Node-targeted libs |
Output ESM; add CJS only if consumers need it (modern Node can `require()` sync ESM: verify your support floor). Preserve modules (`unbundle`) for tree-shaking where useful. No minification for libraries.

## Validate before publish
```bash
npm pack --dry-run                          # file list
npx publint                                 # exports/package.json problems
npx @arethetypeswrong/cli --pack .          # types resolve in node16/bundler modes, ESM/CJS
npm pack && mkdir /tmp/t && cd /tmp/t && npm init -y && npm i /path/to/acme-date-utils-1.0.0.tgz && node -e "import('@acme/date-utils')"
```
Test the packed tarball in a fresh project (ESM, CJS if offered, TS with `moduleResolution: bundler` and `nodenext`).

## Versioning and releases
- SemVer: breaking = removed/changed export, behaviour or Node floor. Types are API.
- Changesets: `npx changeset` per PR -> release PR bumps versions + changelog -> merge publishes. Alternatives: release-please, semantic-release.
- Prereleases: `1.1.0-beta.0` with `npm publish --tag beta`; `latest` stays stable.
- Deprecate rather than delete: `npm deprecate pkg@"<1.2" "message"`; unpublish only within policy limits.

## Publish from CI with provenance
```yaml
permissions: { contents: read, id-token: write }     # OIDC for provenance
steps:
  - uses: actions/checkout@v4
  - uses: actions/setup-node@v4
    with: { node-version: 24, registry-url: "https://registry.npmjs.org" }
  - run: npm ci && npm run check && npm run build
  - run: npm publish --provenance --access public
    env: { NODE_AUTH_TOKEN: "${{ secrets.NPM_TOKEN }}" }       # or npm trusted publishing (OIDC) if configured: verify current npm docs
```
2FA on the npm account/org; granular tokens scoped to the package; never publish from laptops for released versions; pin action versions.

## Docs and DX
README: install, minimal example, API, ESM/CJS note, runtime support. Types with TSDoc comments. `CHANGELOG.md`. License file. `SECURITY.md`. Small API surface; avoid default exports; no import side effects.

## Monorepo notes
npm/pnpm/yarn workspaces; internal deps via `workspace:*` (pnpm/yarn) or version ranges (npm); build in topological order (Turborepo/Nx or `npm run build --workspaces`); publish with Changesets handling inter-package bumps.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Cannot find module` after install | file missing from `files`/wrong `exports` path | `npm pack --dry-run`, publint |
| Types not found in consumer | `types` condition after `import` / missing | put `types` first |
| Works locally not published | resolved via workspace/`src` | test the tarball |
| Dual-package state bugs | both CJS and ESM loaded | ESM-only or stateless wrapper |
| Accidentally published secrets | no `files` allowlist | allowlist + secret scan |
| Install runs scripts | `postinstall` in your package | avoid; consumers distrust |

## Checklist
- [ ] `exports` + `types` + `files` + `engines` + `license`
- [ ] publint + attw clean; tarball tested in fresh project
- [ ] Changesets (or equivalent) and CI publish with provenance
- [ ] No import-time side effects; `sideEffects` accurate
