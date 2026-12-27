# Generics, conditional and mapped types
Read when: writing reusable typed functions/components, building utility types, fixing "type instantiation is excessively deep", or deciding between overloads and generics.
Targets: TypeScript 5.x-7.0 (semantics identical in the native compiler; error message wording may differ).

## Generic function design
```ts
// constrain, infer, return something derived from the input
function pick<T extends object, K extends keyof T>(obj: T, ...keys: K[]): Pick<T, K> {
  const out = {} as Pick<T, K>;
  for (const k of keys) out[k] = obj[k];
  return out;
}
const slim = pick({ id: 1, name: "a", pw: "x" }, "id", "name");   // { id: number; name: string }

// const type parameter: literal inference without `as const` at call sites
function route<const P extends readonly string[]>(...segments: P): P { return segments; }
const r = route("users", ":id");                                     // readonly ["users", ":id"]

// default type parameter + NoInfer to stop unwanted inference sites
function createStore<S, A = { type: string }>(initial: S, reducer: (s: NoInfer<S>, a: A) => S) {}
```
Rules: every type parameter appears at least twice (else it's just `unknown`/the constraint); don't use generics to hide `any`; prefer inference over explicit `<T>` at call sites; return types annotated for exported functions.

## Overloads vs generics vs unions
| Situation | Use |
|---|---|
| Output type depends on input type | generic or conditional return |
| Two unrelated call shapes | overloads (implementation signature hidden) |
| Same shape, several literal modes (`"json"\|"text"`) | generic over mode + lookup table |
| Optional behaviours | options object with union |
```ts
type Modes = { json: unknown; text: string; blob: Blob };
async function read<M extends keyof Modes>(res: Response, mode: M): Promise<Modes[M]> {
  return (await res[mode]()) as Modes[M];          // one internal cast, safe public API
}
```

## Conditional types
```ts
type ElementOf<T> = T extends readonly (infer U)[] ? U : never;
type Awaitedish<T> = T extends PromiseLike<infer U> ? Awaitedish<U> : T;
type Fn<T> = T extends (...a: infer A) => infer R ? { args: A; ret: R } : never;
```
- Distribute over unions by default: `ToArray<string | number>` -> `string[] | number[]`. Prevent with `[T] extends [U]`.
- `infer X extends string` narrows the inferred type (TS 4.7+).
- Use conditional types for return types sparingly; callers can't narrow inside the implementation (needs a cast): keep casts at one spot.

## Mapped types and key remapping
```ts
type Getters<T> = { [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K] };
type Mutable<T> = { -readonly [K in keyof T]-?: T[K] };
type OmitByValue<T, V> = { [K in keyof T as T[K] extends V ? never : K]: T[K] };
type DeepReadonly<T> = T extends (infer U)[] ? readonly DeepReadonly<U>[]
  : T extends object ? { readonly [K in keyof T]: DeepReadonly<T[K]> } : T;
```
Homomorphic mapped types (`[K in keyof T]`) preserve modifiers/optionality. `Record<K, V>` for dictionaries; `{ [k: string]: V }` + `noUncheckedIndexedAccess` for open maps.

## Template literal types
```ts
type Method = "GET" | "POST";
type Path = `/${string}`;
type Endpoint = `${Method} ${Path}`;                       // "GET /users" ok, "get /x" error
type Params<P extends string> = P extends `${string}:${infer K}/${infer R}` ? K | Params<`/${R}`>
  : P extends `${string}:${infer K}` ? K : never;
type U = Params<"/users/:id/posts/:postId">;               // "id" | "postId"
```
Great for event names, route params, CSS tokens; limit recursion depth; huge unions blow up the checker.

## `satisfies`, `as const`, `keyof typeof`
```ts
const routes = { home: "/", user: "/u/:id" } as const satisfies Record<string, `/${string}`>;
type RouteName = keyof typeof routes;
```
`satisfies` validates without widening; `as const` freezes literals; derive types from values (single source of truth) instead of duplicating.

## Variance and `in`/`out`
Function parameters are contravariant under `strictFunctionTypes` (methods are bivariant: use property syntax `onChange: (v: T) => void` for strictness). Annotate variance for performance on big generic interfaces: `interface Box<out T>`, `interface Sink<in T>`.

## Type-level performance
| Smell | Fix |
|---|---|
| "excessively deep and possibly infinite" | cap recursion (tail-recursive conditional types with accumulators), simplify, split |
| Slow editor on one file | `tsc --generateTrace`, find hot type; replace deep conditional with interface/lookup table |
| Union with thousands of members | use `string` + brand/validator, or lookup via `keyof` of a record |
| Intersection chains of many object types | `interface extends` (cached) instead of `&` |
| Inferred huge return types | annotate exported functions; `isolatedDeclarations` for libraries |

## Testing types
```ts
import { expectTypeOf } from "vitest";             // or `tsd` / `expect-type`
expectTypeOf(pick({ a: 1, b: "x" }, "a")).toEqualTypeOf<{ a: number }>();
// @ts-expect-error - must not compile
pick({ a: 1 }, "zzz");
```
Run in CI (`vitest typecheck` or `tsc --noEmit` over `*.test-d.ts`). Treat public types as API: test inference of the main signatures.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Generic arg inferred as `unknown`/union too wide | param appears once or in covariant+contravariant positions | add constraint, `NoInfer`, or split params |
| Conditional type returns `never` for unions | distribution | wrap in tuple `[T] extends [X]` |
| `Type 'X' is not assignable to type 'T'` inside generic | T could be a subtype | cast once at the boundary or restructure with overloads |
| `keyof T` includes `number`/`symbol` | index signatures | `Extract<keyof T, string>` |
| Optional props differ between `Partial` and index access | `exactOptionalPropertyTypes` | model absence explicitly |
| Declaration emit error "inferred type cannot be named" | non-exported referenced type | export it or annotate |

## Checklist
- [ ] Each type parameter used >= twice; constraints minimal
- [ ] No `any` hidden behind generics; casts localized and commented
- [ ] Recursive types bounded; checker time measured when types get complex
- [ ] Public type behaviour covered by type tests
