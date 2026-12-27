# Types and null safety

Read when: fixing null-safety, `late`, dynamic, enum, date/money typing issues. Targets: Dart 3.14.

## types-no-bang — CRITICAL
Incorrect:
```dart
final name = user.profile!.name!; // crashes on missing profile
```
Correct:
```dart
final name = user.profile?.name ?? 'Guest';
// or branch once:
if (user.profile case Profile(:final name?)) { use(name); }
```

## types-late — HIGH
`late` hides initialisation bugs (`LateInitializationError`). Use constructor injection or nullable + guard. `late final` is fine only for lazy, side-effect-free, single assignment (e.g. cached computation).

## types-no-dynamic — CRITICAL
Incorrect: `Map<String, dynamic> json` passed through the app.
Correct: decode once at the data boundary into typed models:
```dart
factory User.fromJson(Map<String, Object?> json) => User(
  id: json['id'] as String,
  email: json['email'] as String,
  age: json['age'] as int?,
);
```
Validate required keys; throw `FormatException` with the key name. Never pass `Map` into UI or domain.

## types-generics — MEDIUM
Always specify type arguments: `<String, int>{}`, `Future<List<Item>>`. `var x = []` infers `List<dynamic>`.

## types-extension-types — MEDIUM
Zero-cost wrappers for IDs and units (Dart 3.3+):
```dart
extension type const UserId(String value) {}
void load(UserId id) {}          // cannot pass an OrderId by mistake
```
Use for ids, money minor units, durations. Do not use to hide mutable state.

## types-enums — MEDIUM
Enhanced enums carry data and behaviour:
```dart
enum Plan {
  free(seats: 1), pro(seats: 10);
  const Plan({required this.seats});
  final int seats;
}
```
Parse unknown server values with a fallback case (`Plan.values.asNameMap()[s] ?? Plan.free`) instead of `byName` that throws.

## types-immutability — HIGH
Fields `final`; collections exposed as unmodifiable; value equality via `==`/`hashCode` (records, `Equatable`-style, or a generator the project already uses). Do not introduce a new codegen package without asking.

## types-dates-money — HIGH
Store instants as UTC `DateTime` (`DateTime.now().toUtc()`), format at the edge with `intl`. Money as integer minor units + currency code, never `double`.

## Type promotion and flow analysis

```dart
String? name;
if (name != null) print(name.length);        // promoted for local variables only
final n = user.name;                          // copy fields/getters to a local to promote
if (n != null) print(n.length);
if (name case final v?) print(v.length);      // pattern binds a promoted local
```
Promotion fails for: non-final fields, getters, top-level mutable variables, variables captured and assigned in closures. Fix by local copy, `final` field, or pattern. `late final` locals allow deferred single assignment with analysis (`late final int x; if (c) { x = 1; } else { x = 2; }`).

## Null-aware toolbox

| Need | Code |
|---|---|
| default | `a ?? b`, `a ??= b` |
| chain | `a?.b?.c`, `a?[0]`, `list?..add(x)` |
| spread | `[...?maybeList]`, `{...?maybeMap}` |
| null-aware element (collection) | `[if (x != null) x]` (Dart 3.8 adds `?x` null-aware elements: verify) |
| non-null or throw | `value ?? (throw StateError('missing id'))` |
| required | `required this.id`; avoid `String? id` + `!` later |
| map lookup | `final v = map[key]; if (v == null) return;` (never `map[key]!` without containsKey reasoning) |

## Collections and immutability

```dart
final xs = List<int>.unmodifiable(input);           // copy + freeze at API boundary
const defaults = <String, Object?>{'retries': 3};   // const collections are deeply immutable
final byId = {for (final u in users) u.id: u};      // collection for
final names = users.map((u) => u.name).toList(growable: false);
final grouped = groupBy(users, (u) => u.team);      // package:collection
```
`List.of` vs `toList()`: both copy; `UnmodifiableListView` wraps without copying (a view: changes in the source show through). Use `whereType<T>()` instead of `where((e) => e is T).cast<T>()`. Sorting: `sorted`/`sortedBy` from package:collection leave the source untouched; `list.sort` mutates.

## Equality and hashing

Records and enums have value semantics for free; classes need `==`/`hashCode` together (freezed, `equatable`, or manual with `Object.hash(a, b)`). Mutable fields in `hashCode` break sets/maps: keep value objects immutable. Compare doubles with tolerance; use integers for money.

## Strings, numbers, parsing

`int.tryParse`, `double.tryParse`, `Uri.tryParse`, `DateTime.tryParse` instead of try/catch around `parse`. `num` → `toInt()` after JSON (`1` may arrive as `1.0`). `BigInt` for huge ids; JS target: ints above 2^53 lose precision on web, so keep ids as strings in APIs.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Null check operator used on a null value` | `!` on late-initialised data | model state explicitly; no `!` |
| `LateInitializationError` | `late` read before assignment | initialise in declaration/constructor or make nullable |
| "can't be accessed because it might be null" on a field | no promotion on fields | local copy |
| Unexpected `List<dynamic>` | untyped literal/JSON | typed literal or `.cast`/`List<T>.from` |
| Shared mutable default | default list/map param | `const []`/`null` + `?? []` |
| Dates off by hours | local vs UTC | store UTC, convert at UI edge |
| Money rounding bugs | double | integer minor units or `decimal` package |

## Checklist

- [ ] No `!` without a stated invariant; no `late` for data that may be absent
- [ ] Public collections unmodifiable or copied
- [ ] Parsing uses `tryParse`; JSON numbers cast via `num`
- [ ] Value objects immutable with consistent `==`/`hashCode`
