---
name: typescript
description: Use for TypeScript 6/7 projects: strict tsconfig, module resolution, native compiler migration, project references and monorepos, type-check performance, ESM/bundler settings.
---

# TypeScript

## Quick rules
- `"strict": true` always, plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `verbatimModuleSyntax`, `isolatedModules`. Never loosen tsconfig to silence errors; ratchet per directory instead.
- `module`/`moduleResolution`: `bundler` for Vite/Next/webpack apps, `nodenext` for Node (explicit `.js` extensions in relative imports). Never `node10`/`classic`.
- TypeScript 7.0 (2026-07-08) is the native Go compiler, same `tsc` binary: `strict` defaults on, `types` defaults to `[]` (list `node`, `vite/client`, test globals explicitly), `rootDir` defaults to the tsconfig dir, `baseUrl`/`es5`/AMD/UMD/`node10`/`downlevelIteration` removed.
- Upgrade 5.x -> 6.0 first (last JS-based release, deprecations), then 7. JS-API consumers (typescript-eslint, ts-morph, API Extractor) stay on the 6 alias until compatible; 7.0 ships no programmatic API (7.1 expected: verify).
- Enable `erasableSyntaxOnly` for code that Node/bundlers strip types from: no enums, namespaces with code or parameter properties.
- No `any` (use `unknown` + narrowing), no blind `as`, no `!` without a proving check; `@ts-expect-error` with a reason, never `@ts-ignore`.
- Types come from runtime schemas at boundaries; see typescript-patterns.
- `import type` for type-only imports; `satisfies` for config objects; `as const` objects over `enum`.
- `skipLibCheck` is fine for apps; libraries emit declarations with `isolatedDeclarations` (see typescript-library-authoring).
- CI: `tsc --noEmit` (or `tsc -b`), type-aware ESLint scoped to source, cached `.tsbuildinfo`; editors must use the workspace TypeScript.
- Measure before optimising types: `tsc --extendedDiagnostics`, `--generateTrace`; annotate exported return types.
- Path aliases are type-level only unless the runtime/bundler resolves them; prefer package.json `#imports` in Node.
- Monorepo: one pattern (project references with `composite` OR source-only internal packages), shared `tsconfig.base.json`.

## Decision table
| Situation | Choose |
|---|---|
| Vite/Next/webpack app | `module: esnext`, `moduleResolution: bundler`, `noEmit` |
| Node service/library | `module: nodenext`, emit with `rootDir`/`outDir` |
| Legacy loose codebase | stepwise strict flags with a `tsconfig.strict.json` ratchet |
| Tools break on 7 | alias `typescript` to the 6 package, run 7 via its native package |

## References
| File | Read when |
|---|---|
| `references/tsconfig-strictness.md` | writing/auditing tsconfig, 7.0 defaults and removals, stepwise strictness, aliases |
| `references/ts7-migration.md` | upgrading to 6/7, dual-compiler package setup, tooling compatibility |
| `references/project-references-monorepo.md` | `tsc -b`, composite projects, monorepo layout, slow type-checking |
| `references/versions.md` | release dates and package names summary |
