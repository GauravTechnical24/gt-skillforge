# Extension types, generics, extensions

Read when: wrapping primitives (ids, money), writing generic repositories/results, adding extension methods, or fixing variance/inference errors.
Targets: Dart 3.3+ (extension types), Dart 3.14. Source: dart.dev/language/extension-types, /generics, /extension-methods.

## Extension types (zero-cost wrappers)

```dart
extension type const UserId(String value) {
  UserId.parse(String raw) : this(raw.trim().toLowerCase());
  bool get isEmpty => value.isEmpty;
}
extension type const Cents(int _) implements int {   // `implements int`: still usable as int
  Cents operator +(Cents o) => Cents(_ + o._);
  String format() => '\$${(_ / 100).toStringAsFixed(2)}';
}
void load(UserId id) {}
load(UserId('a1'));      // ok
// load('a1');           // compile error: String is not UserId
```

| Use | Do not use |
|---|---|
| Typed ids, validated strings, units, JSON views (`extension type Json(Map<String,Object?> _)`) | Runtime type tests: `is UserId` checks the *representation* (`String`) at runtime; erased in `as`/`is`, boxing in `List<Object>` |
| Narrow an API of an existing type | Need polymorphism / dynamic dispatch (use class) |
| Avoid wrapper allocation in hot paths | Need to serialize automatically (json_serializable sees the representation type; add a converter) |

Rules: representation type is a single field; extension types are erased at runtime (`Object` holding a `UserId` is a `String`). Do not put them in `Map<Object,...>` keys expecting distinct identity from raw strings. `implements Representation` exposes its whole interface: leave it off to hide it.

## JSON view pattern

```dart
extension type const ProductJson(Map<String, Object?> _) {
  String get id => _['id'] as String;
  int get priceCents => (_['price_cents'] as num).toInt();
  List<String> get tags => ((_['tags'] ?? const <Object?>[]) as List).cast<String>();
}
```
Good for read-only partial access to big payloads without allocating model objects. Keep casts in this one layer; map to domain entities in repositories.

## Generics

| Need | Write |
|---|---|
| Bound | `class Repo<T extends Entity>` |
| Generic method | `T pick<T>(List<T> xs, bool Function(T) test)` |
| Covariant containers | Dart generics are covariant and checked at runtime: `List<int>` is a `List<num>`; `add` may throw `TypeError`. Prefer `Iterable<num>` for read-only params |
| `void` vs `Never` | `Never` for functions that always throw: helps flow analysis |
| Type alias | `typedef Json = Map<String, Object?>;` `typedef Parser<T> = T Function(Json);` |
| Reified | Types are reified at runtime: `T` is usable in `is T`, `List<T>.empty()`; `switch (T)` is a type-literal compare |

```dart
sealed class Result<T> {
  const Result();
  R fold<R>({required R Function(T) ok, required R Function(Failure) err}) => switch (this) {
        Ok<T>(:final value) => ok(value),
        Err<T>(:final failure) => err(failure),
      };
}
final class Ok<T> extends Result<T> { const Ok(this.value); final T value; }
final class Err<T> extends Result<T> { const Err(this.failure); final Failure failure; }
```

Inference tips: annotate the variable or the closure parameter when `dynamic` appears; use `<Type>[]`/`<K, V>{}` literals; `Future<T>.value`; avoid `List<dynamic>` from `jsonDecode`: cast once.

## Extensions

```dart
extension IterableX<T> on Iterable<T> {
  T? firstWhereOrNull(bool Function(T) test) { for (final e in this) { if (test(e)) return e; } return null; }
}
extension ContextX on BuildContext {
  ThemeData get theme => Theme.of(this);
  TextTheme get text => theme.textTheme;
}
```
Rules: extensions are resolved statically (not on `dynamic`); name clashes with a member always lose to the class member; two imported extensions with same member = ambiguity (use `show`/`hide` or explicit `IterableX(list).m()`). `package:collection` already provides `firstWhereOrNull`, `groupBy`, `sortedBy`: do not rewrite.

## Callable objects, operators, `Comparable`

Implement `Comparable<T>` and use `list.sort()`; override `==` + `hashCode` together (or use freezed/`equatable`/records). For tiny value types prefer records (structural equality for free).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `type 'List<dynamic>' is not a subtype of 'List<String>'` | `jsonDecode` result cast | `(x as List).cast<String>()` or `List<String>.from` |
| `is UserId` always true for any String | erased extension type | use a class if runtime identity matters |
| Extension method "not defined" | not imported / receiver is dynamic | import, give static type |
| `TypeError` on `list.add` | covariant generics | pass `List<T>` exact type; use `Iterable` for reads |
| JSON serializer ignores wrapper | represents underlying type | custom `JsonConverter` |

## Checklist

- [ ] Ids and money are extension types or value classes, not raw `String`/`int`/`double`
- [ ] Generic bounds stated; no `List<dynamic>` leaks past the data layer
- [ ] Extensions small, imported explicitly, no duplicate of package:collection helpers
