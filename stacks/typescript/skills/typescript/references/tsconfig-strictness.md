# tsconfig: strictness, module settings, and recommended presets
Read when: creating or auditing `tsconfig.json`, turning on strict flags in steps, choosing `module`/`moduleResolution`, or fixing path-alias and import errors.
Targets: TypeScript 7.0 (native `tsc`; 2026-07-08) and 6.0. 7.0 defaults and removals are from the TS 7.0 announcement; check devblogs.microsoft.com/typescript for 7.x patch notes.

## What changed in 7.0 (verified against the 7.0 announcement)
| Setting | 7.0 behaviour |
|---|---|
| `strict` | default `true` |
| `module` | default `esnext` |
| `target` | default = latest stable ES before `esnext` |
| `types` | default `[]` (no auto-loading of all `@types/*`): set `["node"]`, `["vitest/globals"]` etc. explicitly, or `["*"]` for the old behaviour |
| `rootDir` | default `./` (tsconfig directory): set it when sources live in `src/` and you emit |
| `noUncheckedSideEffectImports` | default `true` |
| Removed (hard errors) | `target: es5`, `downlevelIteration`, `moduleResolution: node/node10/classic`, `module: amd/umd/systemjs/none`, `baseUrl`, `esModuleInterop:false`, `allowSyntheticDefaultImports:false`, `alwaysStrict:false`, import `assert` (use `with`) |
| CLI | file paths on the command line with a `tsconfig.json` present are an error unless `--ignoreConfig` |
Use `"moduleResolution": "bundler"` (Vite/webpack/Next) or `"nodenext"` (Node ESM/CJS runtime).

## Preset: app with a bundler (Vite/Next)
```jsonc
{
  "compilerOptions": {
    "target": "es2023",
    "lib": ["es2023", "dom", "dom.iterable"],
    "module": "esnext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "types": ["vite/client"],
    "paths": { "@/*": ["./src/*"] },          // 7.0: no baseUrl; paths are relative to this tsconfig
    "noEmit": true,
    "skipLibCheck": true,
    "isolatedModules": true,
    "verbatimModuleSyntax": true,
    "resolveJsonModule": true,
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "erasableSyntaxOnly": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src", "vite.config.ts"]
}
```
## Preset: Node service / library (ESM, emits JS)
```jsonc
{
  "compilerOptions": {
    "target": "es2023", "lib": ["es2023"],
    "module": "nodenext", "moduleResolution": "nodenext",
    "types": ["node"],
    "rootDir": "src", "outDir": "dist",
    "declaration": true, "declarationMap": true, "sourceMap": true,
    "strict": true, "noUncheckedIndexedAccess": true, "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true, "isolatedModules": true, "skipLibCheck": true,
    "noImplicitOverride": true, "erasableSyntaxOnly": true
  },
  "include": ["src"]
}
```
With `nodenext`, relative imports need explicit extensions (`./util.js`, even in `.ts` files); `package.json` `type` decides ESM vs CJS per file. `rewriteRelativeImportExtensions` lets you write `.ts` extensions in source (verify behaviour in your version).

## Flag guide
| Flag | Why / cost |
|---|---|
| `noUncheckedIndexedAccess` | `arr[i]`/`record[k]` become `T \| undefined`: forces checks; biggest real-bug catcher after `strict` |
| `exactOptionalPropertyTypes` | `{a?: string}` rejects explicit `undefined`: separates missing vs undefined; some libraries' types clash |
| `verbatimModuleSyntax` | imports/exports kept as written; require `import type`; replaces `importsNotUsedAsValues` |
| `isolatedModules` | each file transpilable alone (required by esbuild/SWC/Oxc/Babel) |
| `erasableSyntaxOnly` | bans enums, namespaces with code, parameter properties: required for Node's type stripping; keeps code runnable without a compiler |
| `skipLibCheck` | speeds builds; hides broken `.d.ts` in deps (acceptable for apps) |
| `noEmit` | type-check only when a bundler emits |
| `isolatedDeclarations` | libraries: requires explicit exported types, enables fast parallel d.ts emit |
| `useUnknownInCatchVariables` | in `strict`; `catch (e)` is `unknown`: narrow before use |
| `noPropertyAccessFromIndexSignature` | forces `obj["key"]` for index signatures; optional |
| `libReplacement` | default false in 7: leave |

## Stepwise strict adoption (existing JS/loose TS)
1. `allowJs`+`checkJs` off; `tsc --noEmit` baseline error count recorded.
2. Enable one flag at a time in this order: `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`/`strictBindCallApply`, `strictPropertyInitialization`, `useUnknownInCatchVariables`, then `strict: true`.
3. Per-directory ratchet: a `tsconfig.strict.json` that `extends` the base and `include`s only migrated folders; CI runs both; grow the include list.
4. Count `// @ts-expect-error` and `any` with a lint rule; fail on increases.
5. Never use `// @ts-ignore`; `@ts-expect-error` with a reason (it errors when the problem disappears).

## Extending and sharing
`"extends": ["@tsconfig/strictest/tsconfig.json", "./tsconfig.base.json"]` (arrays allowed; later wins; paths resolve relative to the file defining them). Keep a `tsconfig.base.json` in monorepos; per-package `tsconfig.json` sets `include`, `outDir`, `references`.

## Path aliases
Aliases are type-only unless the runtime resolves them: Vite (`resolve.alias`, or `resolve.tsconfigPaths` in Vite 8: verify), Next reads `paths`, Node needs subpath imports instead:
```json
{ "imports": { "#lib/*": "./dist/lib/*.js" } }      // package.json; works at runtime and in nodenext resolution
```
Prefer `#subpath` imports or relative imports for Node services.

## Diagnostics
`tsc --showConfig` (effective config), `tsc --traceResolution | grep <module>`, `tsc --explainFiles`, `tsc --extendedDiagnostics` (timing/memory), `tsc --listFilesOnly`. Native 7.0 flags `--checkers N`, `--builders N`, `--singleThreaded` tune parallelism (experimental).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Cannot find name 'describe'/'process'` after upgrading to 7 | `types` now defaults to `[]` | add `"types": ["node", "vitest/globals"]` |
| Emit lands in `dist/src/...` | `rootDir` default changed | set `"rootDir": "src"` |
| `Option 'baseUrl' has been removed` | 7.0 removal | use `paths` relative to tsconfig, drop `baseUrl` |
| `moduleResolution=node10 removed` | legacy setting | `bundler` or `nodenext` |
| Imports fail only at runtime | alias not resolved by runtime | bundler alias or `#imports` |
| `import x from "cjs"` default is wrong | interop mismatch | align `module`/bundler; `esModuleInterop` is always on now |
| Editor and CLI disagree | different TS versions (workspace vs bundled) | pin workspace TS; select it in the editor |
| `Cannot use 'import type' ...` errors after `verbatimModuleSyntax` | type imports not marked | `import type { T }` / `import { type T }` |

## Checklist
- [ ] `strict` plus `noUncheckedIndexedAccess`, `verbatimModuleSyntax`, `isolatedModules`
- [ ] `moduleResolution` matches the runtime/bundler; no `baseUrl`
- [ ] `types` and `rootDir` explicit
- [ ] `tsc --noEmit` in CI; editor uses the workspace TypeScript
