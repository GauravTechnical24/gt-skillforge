# Migrating to TypeScript 6 and 7 (native compiler)
Read when: upgrading from TS 5.x, adopting the Go-based `tsc`, keeping tools that need the JS API working, or debugging differences between 6 and 7.
Targets: TypeScript 6.0 (2026-03-23, last JS-based release) and 7.0 (2026-07-08, native). Facts below come from the TS 7.0 announcement (devblogs.microsoft.com/typescript); anything marked (verify) was not confirmed.

## Plan
1. Upgrade 5.x -> 6.0 first on its own PR: fix deprecation errors, run full CI.
2. Remove options that 7.0 deletes: `baseUrl`, `moduleResolution: node/node10/classic`, `target: es5`, `module: amd/umd/systemjs/none`, `downlevelIteration`, `esModuleInterop:false`, `allowSyntheticDefaultImports:false`, `alwaysStrict:false`, import `assert`. Defaults that changed: `strict` true, `module` esnext, `types` `[]`, `rootDir` `./`.
3. Add explicit `types` and `rootDir` (their defaults changed).
4. Install 7.0 beside 6 if tools need the old API (below); run `tsc` 7 in CI next to 6 for a week, compare errors.
5. Switch editors to the 7 language server; keep 6 for frameworks whose template checking isn't supported yet (Vue/Svelte/Astro/Angular/MDX tooling as of the 7.0 post: verify current status).
6. Drop 6 once all tools support 7's API (7.1 is expected to ship a new API: verify).

## Packages and binaries
| Goal | package.json |
|---|---|
| Just use 7 | `"typescript": "^7.0.2"` (binary still `tsc`) |
| Tools need 6 JS API (typescript-eslint, ts-morph, framework plugins) but you want 7's `tsc` | `"typescript": "npm:@typescript/typescript6@^6.0.2"` + `"@typescript/native": "npm:typescript@^7.0.2"` |
| Run the old compiler | `tsc6` binary (from `@typescript/typescript6`) |
| Nightlies | `typescript@next` (the earlier `@typescript/native-preview` was the preview channel) |
With the aliased setup, scripts call the 7 compiler through the `@typescript/native` package's bin (verify exact bin name in its package.json) while tools `require("typescript")` and get 6.

## Behaviour differences to expect
- Same type-checking logic; ordering of some union members/diagnostics can differ. 7 forces stable type ordering (`stableTypeOrdering` can't be disabled); 6.0 had `--stableTypeOrdering` to preview it.
- Build speed ~8-12x on full builds (announcement figures); `--watch` rebuilt on a native watcher; parallel type checking: `--checkers <n>` (experimental), project-reference builds `--builders <n>` (experimental); `--singleThreaded` for debugging/determinism.
- JS-based compiler plugins/transformers (`ts-patch`, custom transformers, `ttypescript`) don't work; the programmatic API is absent in 7.0.
- CLI: passing file paths with a `tsconfig.json` in the cwd now errors; use `--ignoreConfig` for ad-hoc compiles or `-p`.
- LSP-based language server; VS Code: extension `TypeScriptTeam.native-preview`, commands "Enable/Disable TypeScript 7 Language Server" (names from the announcement).

## Tooling matrix (check each tool's changelog: verify)
| Tool | Action |
|---|---|
| typescript-eslint | needs the TS JS API: point `typescript` at the 6 alias until its 7-compatible release |
| Vite/esbuild/SWC/Oxc/Babel | transpile only; unaffected, but keep `tsc` for type-checks |
| ts-node/tsx/ts-jest | transpile paths; check ts-jest/ts-node compat; prefer `tsx`, Vitest, Node type stripping |
| API Extractor, ts-morph, TypeDoc | use the 6 alias until they support 7 |
| Next.js | build-time type check uses installed `typescript` (verify with your Next minor) |
| Monorepo build orchestrators | `tsc -b` works; consider `--builders` |

## Codemod-free checklist for code changes
- Replace `import x from "./a.json" assert { type: "json" }` with `with { type: "json" }`.
- Replace `/// <reference types>` dependence with explicit `types`.
- Replace `enum`/`namespace` code with `as const` objects and modules if you adopt `erasableSyntaxOnly`.
- `moduleResolution: bundler|nodenext`, add file extensions for nodenext.
- Remove `"esModuleInterop": false` / `"allowSyntheticDefaultImports": false` settings.

## CI snippet
```yaml
- run: npm ci
- run: npx tsc --noEmit                # 7 (native)
- run: npx tsc6 --noEmit               # optional parity check while migrating (needs the 6 alias package)
```
Measure: `time npx tsc --noEmit`, `tsc --extendedDiagnostics`; record before/after.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| ESLint rule crashes "Cannot read ... of undefined" from TS API | tool bound to 7 without API | alias `typescript` to `@typescript/typescript6` |
| New errors only in 7 | removed options or `types: []` | fix config first, then code |
| Editor shows different errors than CI | editor still on bundled 5/6 | select workspace TS / enable 7 LS |
| Template files (Vue/Svelte) lose checking | 7 language service lacks those | keep 6 for those checks (verify) |
| `ts-patch` transformers stop working | JS plugin API gone | move transforms to bundler plugins |
| `tsc file.ts` ignores flags | tsconfig present, now error | `--ignoreConfig` or `-p` |

## Checklist
- [ ] 6.0 upgrade merged and green before 7
- [ ] Removed options gone; `types`/`rootDir` explicit
- [ ] Tools needing the API pinned to the 6 alias
- [ ] CI runs 7 `tsc --noEmit`; timings recorded
- [ ] Team editors on workspace TypeScript
