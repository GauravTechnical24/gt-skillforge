# Domain modeling: unions, brands, results, builders, narrowing
Read when: modeling state machines/API shapes, preventing ID mix-ups, designing error handling types, writing type guards, or typing events/reducers/configs.
Targets: TypeScript 5.x-7.0. Works with `strict` and `noUncheckedIndexedAccess`.

## Discriminated unions (make illegal states unrepresentable)
```ts
type Remote<T, E = Error> =
  | { status: "idle" }
  | { status: "loading"; startedAt: number }
  | { status: "success"; data: T }
  | { status: "error"; error: E };

function view<T>(r: Remote<T>) {
  switch (r.status) {
    case "idle": return "-";
    case "loading": return "…";
    case "success": return String(r.data);
    case "error": return r.error.message;
    default: return assertNever(r);
  }
}
export function assertNever(x: never): never { throw new Error(`Unhandled: ${JSON.stringify(x)}`); }
```
Replace `{ loading: boolean; data?: T; error?: E }` bags and boolean flags. Same technique for events (`{ type: "added"; item } | ...`), reducers, API variants. Use a lookup table with `satisfies Record<Kind, Handler>` for exhaustive dispatch without `switch`.

## Narrowing toolbox
| Tool | Example |
|---|---|
| `typeof`/`instanceof`/`in` | `if ("error" in res) ...` |
| Equality/truthiness | `if (x != null)` |
| User-defined guard | `function isUser(x: unknown): x is User { ... }` |
| Assertion function | `function assertDefined<T>(v: T \| undefined, msg: string): asserts v is T` |
| Array filter | `arr.filter((x): x is Defined => x != null)` (TS 5.5+ infers many guards) |
| Control-flow with early return | prefer over nested ifs |
Guards must be sound: a guard that returns true for wrong shapes is a lie. Prefer schema-parsing (below) for external data; keep manual guards for internal union discrimination.

## Branded (nominal) types
```ts
declare const brand: unique symbol;
type Brand<T, B extends string> = T & { readonly [brand]: B };
export type UserId = Brand<string, "UserId">;
export type OrderId = Brand<string, "OrderId">;
export const UserId = (s: string): UserId => { if (!/^usr_[a-z0-9]{12}$/.test(s)) throw new Error("bad UserId"); return s as UserId; };
function loadOrder(id: OrderId) {}
loadOrder(UserId("usr_abcdefghijkl"));   // error
```
Single validated constructor per brand; use for IDs, currencies, sanitized HTML, units (`Meters`, `Seconds`), validated emails. With zod: `z.string().brand<"UserId">()`.

## Result and error modeling
```ts
type Ok<T> = { ok: true; value: T };
type Err<E> = { ok: false; error: E };
type Result<T, E> = Ok<T> | Err<E>;
const ok = <T>(value: T): Ok<T> => ({ ok: true, value });
const err = <E>(error: E): Err<E> => ({ ok: false, error });

type ParseError = { code: "EMPTY" } | { code: "TOO_LONG"; max: number };
function parseName(s: string): Result<string, ParseError> {
  if (!s) return err({ code: "EMPTY" });
  return s.length > 80 ? err({ code: "TOO_LONG", max: 80 }) : ok(s.trim());
}
```
Use Results for expected, recoverable domain failures that callers must handle; throw for bugs/infrastructure failures. `catch (e)` is `unknown`: `if (e instanceof HttpError) ...`. Libraries: `neverthrow`, `effect` (full effect system: adopt deliberately).

## Immutability and exact shapes
`readonly` props/arrays (`readonly string[]`, `ReadonlyMap`) for inputs; `as const` for literals; `Object.freeze` only where runtime enforcement matters. `Readonly<T>` is shallow. Use `exactOptionalPropertyTypes` to distinguish absent from `undefined`.

## Configuration and builders
```ts
const config = { port: 3000, mode: "prod" } as const satisfies { port: number; mode: "dev" | "prod" };
// step builder with accumulating generic
class Query<S extends { from?: string } = {}> {
  from<T extends string>(t: T): Query<S & { from: T }> { return this as never; }
  build(this: Query<{ from: string }>): string { return "…"; }      // only callable after from()
}
```
Keep type tricks behind a small, tested API; prefer plain objects + validation to elaborate builders.

## Typed events, emitters, routes
```ts
type Events = { login: { userId: string }; logout: undefined };
class Bus { on<K extends keyof Events>(k: K, f: (p: Events[K]) => void) {} emit<K extends keyof Events>(k: K, ...p: Events[K] extends undefined ? [] : [Events[K]]) {} }
```
Same pattern for Redux-like action maps, RPC contracts (`type Api = { "GET /users": { res: User[] } }`), and i18n keys.

## `unknown`, `any`, `never`, `object`
`unknown` = safe top type (must narrow); `any` = opt-out (ban via ESLint `no-explicit-any`, allow at tiny well-commented seams); `never` = impossible (exhaustiveness); `object`/`{}` rarely right: use `Record<string, unknown>` for dictionaries.

## Enums and alternatives
```ts
export const Role = { Admin: "admin", Member: "member" } as const;
export type Role = (typeof Role)[keyof typeof Role];
```
Avoid `enum`/`const enum` in new code (runtime emit, `erasableSyntaxOnly`/`isolatedModules` issues). Numeric enums are not type-safe for arbitrary numbers in older TS.

## Declaration merging and module augmentation
Prefer explicit types. Use augmentation sparingly (`declare module "express-serve-static-core" { interface Request { user?: User } }`, `declare global`), in one `types/` folder with a comment on why, and keep the file a module (`export {}`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `x is T` guard passes wrong data at runtime | unsound guard | parse with a schema |
| Switch not exhaustive after adding variant | no `never` check | `assertNever` default |
| Brands lost through spread/JSON | structural erasure | re-brand at boundary constructor |
| Optional chaining everywhere | type allows undefined for states that can't exist | model with unions |
| `Object.keys(o)` typed `string[]` | by design | `(Object.keys(o) as (keyof T)[])` with comment or `Object.entries` typed helper |
| Mutating "readonly" via alias | `readonly` is compile-time | copy or freeze at boundary |

## Checklist
- [ ] State modeled as discriminated unions; `assertNever` on switches
- [ ] IDs and units branded with validated constructors
- [ ] Expected failures typed (Result or documented throws); `catch` narrows `unknown`
- [ ] No `any`/non-null `!`/blind `as` without a reason comment
