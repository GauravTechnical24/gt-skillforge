# Errors, data handling, iterators, Temporal and money
Read when: designing error types, parsing untrusted JSON, transforming collections, working with dates/time zones/currency, or using generators/iterator helpers.
Targets: ES2025. Iterator helpers, `Object.groupBy`, `Set` methods, `Temporal`, `Error.isError`: confirm support in your runtimes (Node 26 has Temporal by default; browser support: verify).

## Error design
```js
export class AppError extends Error {
  constructor(message, { code, status = 500, cause, details } = {}) {
    super(message, { cause });
    this.name = new.target.name;
    this.code = code; this.status = status; this.details = details;
  }
}
export class NotFoundError extends AppError { constructor(what, opts) { super(`${what} not found`, { code: "NOT_FOUND", status: 404, ...opts }); } }

try { await db.get(id); }
catch (e) { throw new AppError("Could not load order", { code: "ORDER_LOAD_FAILED", cause: e }); }   // keep the cause
```
- Throw `Error` objects only. Preserve `cause`. Add context, don't swallow. Catch at boundaries (HTTP handler, job runner, UI error boundary), not everywhere.
- Operational errors (bad input, timeouts, not found) -> handle/report. Programmer errors (TypeError, invariant broken) -> crash/log loudly.
- Discriminate with `instanceof` or `code` strings; across realms/iframes use `Error.isError(e)` where available (verify) or check `name`.
- Expected failures in pure logic can return `{ ok, value | error }` instead of throwing; pick one convention per module.
- `finally` for cleanup; `using`/`await using` (explicit resource management, verify runtime support) for disposables.
- `AggregateError` for multiple failures; `Promise.any` produces one.
- Log once at the boundary with the whole `cause` chain; never log secrets.

## Parsing untrusted data
```js
function parseJson(text) {
  try { return JSON.parse(text); } catch (e) { throw new AppError("Invalid JSON", { code: "BAD_JSON", status: 400, cause: e }); }
}
```
Parse -> validate shape with a schema library (zod/valibot/ajv) -> use. Reject `__proto__`/`constructor` keys when merging into objects (prototype pollution): use `Object.create(null)` or `Map`, never recursive-merge untrusted input. `JSON.parse` revivers must not execute logic from data.

## Collections
| Task | Modern form |
|---|---|
| Sorted copy | `arr.toSorted((a, b) => a.n - b.n)`; also `toReversed`, `toSpliced`, `with(i, v)` |
| Last element | `arr.at(-1)`; `findLast`, `findLastIndex` |
| Group | `Object.groupBy(items, f)` / `Map.groupBy` |
| Unique/set math | `a.union(b)`, `intersection`, `difference`, `isSubsetOf` (verify support) |
| Deep copy | `structuredClone(v)` (no functions/DOM nodes/class prototypes) |
| Entries | `Object.fromEntries(Object.entries(o).map(...))` |
| Dedup by key | `new Map(items.map(i => [i.id, i])).values()` |
| Chunking | `for (let i=0;i<a.length;i+=n) a.slice(i,i+n)` |
| Safe property | `o?.a?.[k] ?? def` |
Use `Map`/`Set` for dynamic keys; plain objects for fixed shapes. `localeCompare`/`Intl.Collator` for human sorting. Sorting is stable.

## Iterators and generators
```js
function* take(n, it) { let i = 0; for (const x of it) { if (i++ >= n) return; yield x; } }
const ids = users.values().filter(u => u.active).map(u => u.id).take(10).toArray();   // iterator helpers (verify support)
```
Prefer lazy iterator helpers for large/infinite sequences; arrays for small data. `return()` runs on early exit (`break`), so put cleanup in `finally` inside generators.

## Dates and time
- Store/transport instants as UTC ISO-8601 strings or epoch ms; convert for display with `Intl.DateTimeFormat(locale, { timeZone })`.
- `Temporal` (verify browser support; polyfill `@js-temporal/polyfill` otherwise):
```js
const now = Temporal.Now.instant();
const meeting = Temporal.ZonedDateTime.from("2026-03-29T09:00[Europe/Berlin]");
const later = meeting.add({ days: 1 });                // calendar-aware, DST-safe
const d = Temporal.PlainDate.from("2026-12-25").add({ months: 1 });
Temporal.Instant.compare(a, b);
```
- Legacy `Date`: months are 0-based, parsing non-ISO strings is implementation-defined, `new Date("2026-01-01")` is UTC while `new Date("2026-01-01T00:00")` is local. Never do day math with ms * 86400000 across DST.
- Durations/relative time: `Intl.RelativeTimeFormat`, `Intl.DurationFormat` (verify).

## Money and numbers
Integer minor units + currency code (`{ amount: 1999, currency: "EUR" }`); `BigInt` for IDs > 2^53; never `0.1 + 0.2` for money; round with explicit rule; format with `Intl.NumberFormat(locale, { style: "currency", currency })`. Parse user numeric input per locale explicitly.

## Text and i18n
`Intl.PluralRules`, `Intl.ListFormat`, `Intl.Segmenter` (grapheme-safe length), `str.normalize("NFC")` before comparing, `localeCompare` with options, `toLocaleLowerCase(locale)`, `String.prototype.isWellFormed()`. Never build sentences by concatenation: use message formats (ICU/MessageFormat libraries).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `Cannot read properties of undefined` | assumed shape | validate at boundary, `?.` where optional is real |
| Error lost root cause | `throw new Error(e.message)` | `{ cause: e }` |
| Dates off by a day | UTC vs local parse | ISO with offset/Temporal |
| Object shared between callers mutated | shallow copy | `structuredClone`/immutable update |
| `sort()` mutated state | in-place | `toSorted` |
| `JSON.stringify` drops `undefined`/BigInt throws | semantics | custom replacer / string IDs |

## Checklist
- [ ] Custom errors with `cause` and stable `code`
- [ ] External JSON parsed in try/catch and schema-validated
- [ ] Non-mutating array methods on shared data
- [ ] Time as UTC/Temporal; money as integers
