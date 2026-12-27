# Typing and packaging a TypeScript library
Read when: publishing a TS package (ESM/CJS), configuring `exports` + `types`, generating `.d.ts`, running type-correctness checks, or making a library tree-shakeable.
Targets: TypeScript 6/7, Node 20.19+/22+/24/26, npm 10+. Tool versions (tsdown/tsup, publint, attw): verify with `npm view`.

## Decide the shape
| Consumers | Ship |
|---|---|
| Modern bundlers and Node >= 20.19/22.12 (can `require()` ESM) | ESM only (verify your support floor) |
| Wide range incl. old Node/CJS apps | dual ESM + CJS with separate `.d.ts`/`.d.cts` |
| Internal monorepo packages | source-only package (`exports` -> `.ts`), no build |
| CLI | ESM + `bin` |

## package.json (ESM only)
```json
{
  "name": "@acme/kit", "version": "1.0.0", "type": "module", "license": "MIT",
  "exports": {
    ".": { "types": "./dist/index.d.ts", "default": "./dist/index.js" },
    "./client": { "types": "./dist/client.d.ts", "default": "./dist/client.js" },
    "./package.json": "./package.json"
  },
  "files": ["dist"], "sideEffects": false,
  "engines": { "node": ">=20.19" },
  "peerDependencies": { "react": "^18 || ^19" }, "peerDependenciesMeta": { "react": { "optional": true } },
  "scripts": { "build": "tsdown", "typecheck": "tsc --noEmit", "check:pkg": "publint && attw --pack ." }
}
```
## Dual package
```json
"exports": { ".": {
  "import": { "types": "./dist/index.d.ts",  "default": "./dist/index.js" },
  "require": { "types": "./dist/index.d.cts", "default": "./dist/index.cjs" } } }
```
Nested `types` per condition is required: a `.d.ts` in an ESM package describes ESM; CJS consumers need `.d.cts`. Avoid stateful singletons across both builds (dual-package hazard).

## tsconfig for the library
```jsonc
{ "compilerOptions": {
  "target": "es2022", "lib": ["es2023"], "module": "nodenext", "moduleResolution": "nodenext",
  "declaration": true, "declarationMap": true, "sourceMap": true, "outDir": "dist", "rootDir": "src",
  "strict": true, "noUncheckedIndexedAccess": true, "verbatimModuleSyntax": true, "isolatedModules": true,
  "isolatedDeclarations": true, "skipLibCheck": true, "types": [] },
  "include": ["src"] }
```
- `isolatedDeclarations`: forces explicit types on exports so declaration emit is fast and per-file (also enables bundler-side d.ts generation).
- `types: []` keeps ambient globals out of your public types; reference Node/DOM types only where needed.
- Use explicit `.js` extensions in relative imports (nodenext).
- Target the lowest ES level you support; don't transpile syntax Node/browsers already run.

## Building
| Tool | Command | Notes |
|---|---|---|
| tsdown (Rolldown) | `tsdown` with `tsdown.config.ts` (`entry`, `format`, `dts: true`) | successor to tsup (verify status) |
| tsup (esbuild) | `tsup src/index.ts --format esm,cjs --dts` | maintained? verify |
| unbuild | mkdist/rollup, stubbing | |
| Vite library mode | UI libs with CSS | + `vite-plugin-dts` |
| plain `tsc` | emits per-file ESM + d.ts | simplest, preserves modules (best tree-shaking) |
Don't minify libraries; keep `sideEffects` accurate; externalize `dependencies` and `peerDependencies`.

## Public API discipline
- One `src/index.ts` with explicit named exports; internal modules not exported; no `export *` from internals.
- Types are API: exported type changes are semver-relevant. Run API Extractor (`@microsoft/api-extractor`: check TS 7 support, verify) or `tsc --declaration` diffing (`api-extractor`-like report committed to git) in CI.
- TSDoc comments (`@param`, `@example`, `@deprecated`, `@since`) show in editors.
- Avoid leaking dependency types: re-export what you expose.
- Generic defaults and overloads documented; breaking inference changes count as breaking.

## Verify the published artifact
```bash
npm pack --dry-run
npx publint
npx @arethetypeswrong/cli --pack .        # checks node16 CJS/ESM, bundler resolution
```
Consumer matrix test: temp projects for (a) Vite + `moduleResolution: bundler`, (b) Node ESM + `nodenext`, (c) Node CJS + `nodenext` (if dual), (d) older TS if you promise support (`typesVersions` only when needed). Use `are-the-types-wrong` output "Masquerading as ESM/CJS" as a hard failure.

## Supporting multiple TS versions
Declare `"peerDependencies": { "typescript": ">=5.4" }` only if you ship transformers/types requiring it. Test types against min and latest (ts matrix in CI: `npm i -D typescript@5.4` job running `tsc --noEmit` on a consumer fixture). Avoid new TS-only syntax in `.d.ts` unless you accept the floor (downlevel with `downlevel-dts`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "Could not find a declaration file" | `types` missing/after wrong condition | `types` first inside each condition |
| Consumers get `any` | d.ts not shipped / `files` excludes | `npm pack --dry-run` |
| ESM consumer gets "default is not a function" | CJS interop shape | named exports; test both |
| Huge bundle for consumers | barrel + side effects | per-file modules, `sideEffects:false` |
| `isolatedDeclarations` errors | inferred exports | annotate return types |
| Types resolve to `src` in monorepo but not published | path alias leaked into d.ts | no aliases in public types |

## Checklist
- [ ] `exports` with `types` first; `files` allowlist; `engines`
- [ ] publint and attw pass; tarball installed in fresh consumers
- [ ] Public API explicit, documented (TSDoc), diffed in CI
- [ ] No aliases/ambient globals leaking into `.d.ts`
