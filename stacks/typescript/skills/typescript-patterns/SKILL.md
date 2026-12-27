---
name: typescript-patterns
description: Use for advanced TypeScript typing: generics, conditional/mapped/template types, discriminated unions, branded IDs, Result types, zod/valibot validation at boundaries and type-safe APIs.
---

# TypeScript patterns

## Quick rules
- Model state with discriminated unions, not boolean flags or optional-field bags; end every `switch` with an `assertNever(x: never)` default.
- External data is `unknown` until parsed by a runtime schema (zod, valibot, ArkType, Ajv); infer the type from the schema (`z.infer`), distinguish `z.input` and output types; never `as` a `req.body`.
- Validate env at startup (`Env.parse(process.env)`), fail fast, never log it.
- Brand IDs and units (`UserId`, `Cents`) with one validated constructor each.
- Expected domain failures: `Result<T, E>` with a typed error union; bugs and infra failures throw; `catch (e)` is `unknown`, narrow it.
- Generics: constrain, let inference work, every type parameter appears at least twice, use `const` type parameters for literal inference, `NoInfer` to block wrong inference sites.
- Prefer `interface extends` over long `&` chains; annotate exported return types; keep conditional types small and tested.
- Distributive conditional types: wrap in `[T] extends [U]` to prevent distribution.
- `satisfies` validates without widening; `as const` + `keyof typeof` derives types from values (single source of truth).
- Method parameter bivariance: declare callbacks as properties (`onChange: (v: T) => void`) for strict checking.
- Type-test public APIs (`expectTypeOf`, `@ts-expect-error`), and measure checker cost when types get deep.
- Reject unknown keys at trust boundaries (`.strict()`), cap sizes, return stable problem-details errors.
- Share DTO schemas between client and server through one package; don't ship server-only schemas to the browser.
- Avoid `enum`; use `as const` objects. Module augmentation only in one documented `types/` file.

## Decision table
| Need | Use |
|---|---|
| Different output type per input literal | generic with lookup table |
| Two unrelated call shapes | overloads |
| Closed set of variants | discriminated union |
| Prevent ID mixups | branded type |
| Validate + type input | schema + `infer` |
| Type-safe full stack, TS both sides | shared schemas, tRPC/Hono RPC, or OpenAPI codegen |

## References
| File | Read when |
|---|---|
| `references/generics-conditional-types.md` | writing generic utilities, conditional/mapped/template types, type perf |
| `references/domain-modeling-patterns.md` | unions, narrowing, brands, Result, builders, typed events |
| `references/runtime-validation-boundaries.md` | zod/valibot schemas, env validation, shared contracts, typed fetch clients |
