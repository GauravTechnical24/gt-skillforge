# Project references, monorepos and build performance
Read when: splitting a codebase into packages with TypeScript, using `tsc -b`, sharing config, speeding up type-checking, or fixing slow editors/CI.
Targets: TypeScript 6/7 (`--build`, `composite`); 7's `--builders`/`--checkers` are experimental (verify). Package managers: npm/pnpm/yarn workspaces.

## When to use references
| Situation | Use |
|---|---|
| One app, one tsconfig | no references |
| Separate test/node/browser environments with different `lib`/`types` | solution-style tsconfig with references |
| Monorepo with internal packages that emit declarations | `composite` + references + `tsc -b` |
| Internal packages consumed as source by a bundler | "internal packages" pattern: `exports` -> `.ts`, no emit, no references needed |
Pick one pattern per repo.

## Solution-style app (browser + node configs)
```jsonc
// tsconfig.json  (solution file: no files itself)
{ "files": [], "references": [{ "path": "./tsconfig.app.json" }, { "path": "./tsconfig.node.json" }] }
// tsconfig.app.json
{ "extends": "./tsconfig.base.json",
  "compilerOptions": { "composite": true, "tsBuildInfoFile": "./node_modules/.tmp/app.tsbuildinfo", "lib": ["es2023","dom"], "types": ["vite/client"], "noEmit": true },
  "include": ["src"] }
// tsconfig.node.json
{ "extends": "./tsconfig.base.json",
  "compilerOptions": { "composite": true, "tsBuildInfoFile": "./node_modules/.tmp/node.tsbuildinfo", "lib": ["es2023"], "types": ["node"], "noEmit": true },
  "include": ["vite.config.ts", "scripts"] }
```
Run `tsc -b` (builds in dependency order, incremental). With `noEmit` and `composite` together verify your version's behaviour (Vite templates use this pattern).

## Monorepo with emitted packages
```
repo/
  tsconfig.base.json        # shared strict options, no include
  tsconfig.json             # { "files": [], "references": [{ "path": "packages/core" }, ...] }
  packages/core/tsconfig.json   # extends base; composite; declaration; outDir dist; rootDir src
  packages/api/tsconfig.json    # references: [{ "path": "../core" }]
```
```jsonc
// packages/core/tsconfig.json
{ "extends": "../../tsconfig.base.json",
  "compilerOptions": { "composite": true, "declaration": true, "declarationMap": true, "rootDir": "src", "outDir": "dist", "types": [] },
  "include": ["src"] }
```
- Dependencies between packages: workspace protocol in `package.json` (`"@acme/core": "workspace:*"` for pnpm/yarn; npm uses version ranges and symlinks) **and** a `references` entry. They must agree.
- `declarationMap: true` lets "go to definition" land on source.
- Build: `tsc -b` at root; clean: `tsc -b --clean`; watch: `tsc -b -w`; force: `tsc -b --force`.
- `paths` aliases to sibling packages' source break `composite` boundaries: use package names resolved through `node_modules`.

## "Internal packages" (source-only) pattern
```json
// packages/ui/package.json
{ "name": "@acme/ui", "private": true, "type": "module", "exports": { ".": "./src/index.ts" } }
```
The consuming app's bundler/Next (`transpilePackages`) compiles it; type-check each package with `tsc --noEmit`. Fast DX, no build step, but not publishable.

## Shared config packages
Publish `@acme/tsconfig` with `base.json`, `node.json`, `react.json`; consumers `"extends": "@acme/tsconfig/react.json"`. Resolution of `extends` is relative to the config file location (package exports apply: verify).

## Performance playbook
| Measure | Command |
|---|---|
| Totals and phases | `tsc --extendedDiagnostics` |
| Files included (unexpected `node_modules` globs?) | `tsc --listFilesOnly \| wc -l`, `--explainFiles` |
| Slow types/instantiations | `tsc --generateTrace trace/` then open in Perfetto/`chrome://tracing`; `@typescript/analyze-trace` |
Fixes: set `include`/`exclude` tightly; `skipLibCheck`; `incremental` + `tsBuildInfoFile` cached in CI; replace huge union/intersection types with interfaces/named types; annotate exported function return types (`isolatedDeclarations` for libraries); avoid deep recursive conditional types; split packages so projects are < ~2k files; upgrade to 7 (native, parallel). Type-aware ESLint is often slower than `tsc`: scope it.

## CI caching
Cache `**/*.tsbuildinfo` and `dist` keyed on lockfile + `tsconfig*` + source hash (Turborepo/Nx remote cache handle this). Run `tsc -b` once at root rather than per package.

## Editors
VS Code uses the nearest tsconfig per file: ensure each file is `include`d by exactly the right project (tests included in a project with test types). "TypeScript: Select Version" -> workspace version. Restart TS server after config changes. Big monorepos: open the package folder as a workspace.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Referenced project must have setting "composite": true` | missing flag | add to the referenced project |
| `File is not listed within the file list of project` | file outside `include` | include it or remove cross-project import |
| Stale types after editing a dependency | didn't rebuild | `tsc -b` (not `tsc -p`) |
| Duplicate React/types in monorepo | multiple versions | single version via workspace overrides/`pnpm dedupe` |
| Go-to-definition opens `.d.ts` | no declaration maps | `declarationMap`, or source-only package |
| Cyclic references error | package cycle | extract shared code to a leaf package |

## Checklist
- [ ] One monorepo pattern; references match package dependencies
- [ ] `composite` + `declaration` where emitting; `tsc -b` in CI with cached buildinfo
- [ ] Shared base config; per-environment `lib`/`types`
- [ ] Perf traces taken before optimising
