---
name: typescript
description: Use for TypeScript: strict config, types vs interfaces, generics, narrowing, schema validation at boundaries, tsconfig, TS 6/7 migration.
---

# TypeScript

- `"strict": true` always; also `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `verbatimModuleSyntax`. Don't weaken tsconfig to make errors vanish.
- Model states with discriminated unions and exhaustive `switch` (`satisfies never` check); avoid `any` (use `unknown` + narrowing); avoid `as` casts and non-null `!` unless a prior check proves it.
- Types come from runtime schemas at boundaries: validate API input, env vars and JSON with Zod/Valibot/ArkType and infer types (`z.infer`); never trust `JSON.parse` results.
- `type` for unions/aliases, `interface` for extendable object shapes; `readonly` data; generics with constraints, no over-abstraction; `satisfies` for config objects.
- Imports: `import type` for types; path aliases only if the bundler/runtime resolves them.
- Run `tsc --noEmit` in CI; lint with typescript-eslint (type-aware rules).
- **TS 6 / 7:** TypeScript 6.0 (2026-03-23) is the last JS-based release and changes defaults; TypeScript 7.0 (2026-07-08) is the native Go compiler (~8-12x faster builds, same type-checking logic). Upgrade 5.x → 6 first, fix deprecations, then 7. JS-based compiler plugins/transformers do not work in 7; programmatic API is slated for 7.1 (a `typescript6` alias keeps tools working meanwhile). Details: `references/versions.md`.
