---
name: typescript-patterns
description: Use when solving advanced TypeScript typing problems: generics, conditional and mapped types, discriminated unions, branded types, zod/valibot inference, module boundaries and type-safe APIs.
---
# TypeScript patterns

## Model the domain with unions
```ts
type Result<T, E = Error> = { ok: true; value: T } | { ok: false; error: E };

type Shape =
  | { kind: "circle"; r: number }
  | { kind: "rect"; w: number; h: number };

function area(s: Shape): number {
  switch (s.kind) {
    case "circle": return Math.PI * s.r ** 2;
    case "rect": return s.w * s.h;
    default: { const _exhaustive: never = s; return _exhaustive; }
  }
}
```
Discriminated unions beat optional-field bags and boolean flags. Add an exhaustiveness check (`never`) so new variants break the build. Use `satisfies` to check a value against a type without widening it.

## Boundaries: parse, don't assume
External data (HTTP, storage, env, `JSON.parse`) is `unknown`. Validate with a runtime schema (zod, valibot, arktype) and **infer the type from the schema** (`type User = z.infer<typeof UserSchema>`) so type and validator cannot drift. Inside the boundary, trust types.

## Generics
- Constrain (`<T extends { id: string }>`), let inference work (avoid explicit type args at call sites), keep generic parameters few. Default type params for ergonomics. Use `const` type parameters to infer literal types: `function tuple<const T extends readonly unknown[]>(x: T) {}`.
- Prefer overloads or union params only when they reduce call-site noise; otherwise a generic function.
- If a type needs more than a few lines of conditional logic, simplify the design: unreadable types are a bug.

## Utility types worth knowing
`Partial`, `Required`, `Readonly`, `Pick`, `Omit`, `Record`, `Extract`, `Exclude`, `NonNullable`, `ReturnType`, `Parameters`, `Awaited`, `Uppercase`/template literal types. Mapped types with key remapping (`as` clauses) and conditional types with `infer` are the advanced tools; use them in small, well-named helper types.

## Branded types for IDs and units
```ts
type Brand<T, B extends string> = T & { readonly __brand: B };
type UserId = Brand<string, "UserId">;
const asUserId = (s: string) => s as UserId;   // single, validated conversion point
```
Prevents passing an `OrderId` where a `UserId` is expected.

## Do and don't
- `unknown` over `any`; narrow with `typeof`, `in`, `instanceof`, user-defined guards (`x is T`) and assertion functions. No blanket `as` casts; each `as` needs a reason. No `// @ts-ignore` (use `@ts-expect-error` with explanation when truly needed).
- `interface` for object shapes that may be extended/merged, `type` for unions/intersections/mapped. Be consistent with the repo.
- Prefer `readonly` arrays/props for inputs; `as const` objects + `keyof typeof` over enums for most cases; `enum`/`const enum` only if the repo uses them (mind `isolatedModules`/`erasableSyntaxOnly`).
- Do not export types that leak internals; public API types are part of semver.
- `import type` for type-only imports; `verbatimModuleSyntax` on; ESM with explicit extensions where the runtime requires them.

## Performance of types
Deep recursive conditional types and giant unions slow the checker: measure with `tsc --extendedDiagnostics`, split types, avoid unbounded recursion, and use project references/incremental builds in monorepos.

## Done
No new `any`/`as` without justification · exhaustiveness checks on unions · boundary data validated at runtime · `tsc --noEmit` clean.
