# Sealed classes, records, patterns

Read when: modelling states/failures as sealed hierarchies, using records and pattern matching, or reviewing `switch` code. Targets: Dart 3.14.

## pat-sealed-state — HIGH
Model UI/state/failures as a closed hierarchy; the compiler then forces every case.
```dart
sealed class LoadState<T> { const LoadState(); }
final class Loading<T> extends LoadState<T> { const Loading(); }
final class Loaded<T>  extends LoadState<T> { const Loaded(this.data); final T data; }
final class Failed<T>  extends LoadState<T> { const Failed(this.error); final AppFailure error; }

Widget build(LoadState<Item> s) => switch (s) {
  Loading() => const Spinner(),
  Loaded(:final data) => ItemView(data),
  Failed(:final error) => ErrorView(error),
};
```
Incorrect: `bool isLoading; Item? data; String? error;` (allows impossible states).

## pat-records — MEDIUM
Use records for small multi-returns; named fields for readability; a class once it gains behaviour or crosses a module.
```dart
({int page, bool hasMore}) pageInfo(Response r) => (page: r.page, hasMore: r.next != null);
final (:page, :hasMore) = pageInfo(r);
```

## pat-switch-guards — MEDIUM
```dart
String label(Order o) => switch (o) {
  Order(status: Status.paid, :final total) when total > 10000 => 'Big paid',
  Order(status: Status.paid) => 'Paid',
  _ => 'Other',
};
```
Use `_` only for genuinely open domains (ints, strings). Never for sealed types.

## pat-destructure-json — HIGH
Safe JSON reads without casts everywhere:
```dart
if (json case {'id': String id, 'tags': List tags}) { ... }
```
Still validate at one boundary; do not spread patterns across UI code.

## pat-class-modifiers — MEDIUM
`sealed` closed set in your library · `final class` no subtyping · `interface class` implement-only · `base class` extend-only · `mixin class` both. Default new public classes to `final` unless extension is a design goal.

## pat-callable-and-ext — LOW
Extension methods for readable helpers (`BuildContext.theme`), kept in `core/extensions/`; do not add extensions on `Object`/`dynamic`.

## Pattern catalogue

| Pattern | Example | Use |
|---|---|---|
| Constant | `case 200:` / `case Status.ok:` | literal match |
| Variable | `case final int n when n > 0:` | bind with guard |
| Type test + bind | `case String s:` | narrow `Object` |
| Null-check / assert | `case final v?:` / `case final v!:` | unwrap nullable (`!` throws) |
| List | `case [final first, ..., final last]:` / `[_, _]` / `[...]` | fixed-shape lists |
| Map | `case {'id': int id}:` | subset of keys; extra keys allowed |
| Record | `case (int x, int y):` / `(x: 0, :final y)` | tuples |
| Object | `case Point(x: 0, :final y):` | getters via named subpatterns |
| Logical | `case 1 || 2:` / `case final int n && > 0:` (relational `> 0`, `<= 5`) | or / and |
| Cast | `case [final x as int]:` | cast within pattern |
| Rest | `case [final head, ...final tail]:` | list tails |
Statements: `if (x case Foo(:final v))`, `final (a, b) = rec;`, `for (final (k, v) in pairs)`, `for (final MapEntry(:key, :value) in map.entries)`.

## Exhaustiveness rules

- The compiler checks `switch` over `sealed`, `enum`, `bool`, nullable of those, and records/sealed combinations (`switch ((a, b)) { (Loading(), _) => ..., }`).
- Adding a subtype produces compile errors at every non-exhaustive switch: that is the feature; do not add `_`/`default`.
- Switch expression arms evaluate top-down; put guarded arms before unguarded ones.
- Cases on non-sealed class hierarchies are never exhaustive: add `_ =>` or make the base `sealed`.

## Result + switch in UI

```dart
Widget build(BuildContext c, WidgetRef ref) => switch (ref.watch(itemsProvider)) {
  AsyncData(:final value) when value.isEmpty => const EmptyView(),
  AsyncData(:final value) => ItemList(value),
  AsyncError(:final error) => ErrorView(error: error, onRetry: () => ref.invalidate(itemsProvider)),
  _ => const Spinner(),
};
```
(Riverpod `AsyncValue` is itself sealed in Riverpod 3: verify subtype names against the installed version.)

## Records vs classes vs sealed

| Use | When |
|---|---|
| Record | private helper results, tuple returns, map keys (structural equality), `Future.wait` pairs |
| Class / freezed | has behaviour, identity, JSON, crosses modules |
| Sealed | closed set of alternatives with different data |
| Enum | closed set with same shape (enhanced enums for fields/methods) |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "The type X is not exhaustively matched" | missing subtype or non-sealed base | add case or seal |
| Unreachable case warning | earlier pattern subsumes it | reorder |
| `StateError` from `case final v!` | `!` pattern on null | use `?` pattern |
| Deep patterns unreadable | nested destructuring | extract getter or local variable |
| Map pattern matches unexpected input | extra keys allowed | add explicit checks or validate in decoding layer |
| Record equality surprises | named vs positional differ | keep one shape per API |

## Checklist

- [ ] No `default`/`_` arms on sealed or enum switches
- [ ] Sealed subtypes are `final` (or `base`) unless extension is intended
- [ ] Patterns stay shallow; JSON destructuring only in the decoding layer
