# Dart 3.x language features by version

Read when: choosing which syntax the project's SDK constraint allows, or modernising old Dart code.
Targets: Dart 3.14 (stable 2026-11-11). Source: dart.dev/guides/whats-new, dart.dev/language/evolution. Unverified items marked (verify).

## Version gate (set `environment: sdk:` first)

| Dart | Feature | Notes |
|---|---|---|
| 3.0 | Records, patterns, `sealed`/`final`/`base`/`interface` class modifiers, `switch` expressions, sound null safety mandatory | `mixin class`, exhaustive switch |
| 3.3 | Extension types | zero-cost wrappers |
| 3.7 | Wildcard `_` params and variables non-binding; new formatter style (tall style) | |
| 3.10 | Dot shorthands | `.new()`, `.red`, `.fromJson(x)` when the context type is known |
| 3.12 | Private named parameters; experimental primary constructors | primary constructors behind `--enable-experiment` (verify) |
| 3.13 | Primary constructors docs expanded (enums, const) | still gated unless announced stable (verify) |
| 3.14 | `dart migrate` helper, faster Wasm, no new language features | |
| Macros | Paused indefinitely; docs removed in 3.7 | Use `build_runner` codegen. Do not write `@Macro` code |

Raise the floor only when needed: `sdk: ^3.10.0` for dot shorthands. Libraries published to pub.dev keep the lowest floor that compiles.

## Dot shorthands (3.10)

```dart
Color c = .fromARGB(255, 255, 0, 0);  // static members/constructors of the context type
final padding = EdgeInsets.all(8);
Alignment a = .center;               // Alignment.center
MainAxisAlignment m = .spaceBetween;
final user = User.fromJson(json);    // unchanged; shorthand: `User u = .fromJson(json);`
List<Duration> ds = [.zero, .new(seconds: 1)];
```
Rules: works only when the expected type is statically known (assignments, arguments, `==` comparisons to enums, switch cases). Not for `var x = .red;`. Do not use where it hurts readability (long chains, ambiguous types).

## Private named parameters (3.12, verify exact form)

```dart
class Account {
  Account({required this._id});   // callers write Account(id: 1)
  final int _id;
}
```
Replaces the `Account({required int id}) : _id = id;` initializer boilerplate. Check `dart analyze` accepts it with the project's SDK floor.

## Primary constructors (experimental, verify)

Intent: declare fields in the class header, e.g. `class Point(final int x, final int y);`. Use only if the project already enables the experiment; otherwise stay with standard constructors and records. Check dart.dev/language/primary-constructors before using.

## Modernisation map

| Old | New |
|---|---|
| `if (x is Foo) { x.bar }` on a field | `if (x case Foo(:final bar))` |
| `switch` with `break`/`default` | `switch` expression, exhaustive |
| Tuple helper class | record `(int, String)` or named `({int id, String name})` |
| `abstract class Failure` + `is` checks | `sealed class Failure` + `switch` |
| `Future.wait([a(), b()])` with casts | `final (x, y) = await (a(), b()).wait;` |
| `List<int>? l; l == null ? [] : l` | `l ?? const []` |
| `_` used as a real name | wildcard `_` (3.7+): never read it |
| `class Id { final int v; }` wrappers | `extension type const Id(int v)` |
| `Enum.values.firstWhere(..., orElse)` | `Enum.values.byName(s)` / `.asNameMap()` |

## Enhanced enums and mixins

```dart
enum Plan {
  free(1), team(10);
  const Plan(this.seats);
  final int seats;
  bool get isPaid => this != free;
}
```
`mixin class` allows both `with` and `extends`. `base mixin` restricts to same-library implementations. `interface class` can be implemented but not extended outside its library.

## Class modifier decision

| Want | Modifier |
|---|---|
| Closed set, exhaustive switch | `sealed` (implicitly abstract; subtypes in same library) |
| Public API others may use but not subclass | `final class` |
| Others may extend but must call your constructor | `base class` |
| Contract only | `interface class` / `abstract interface class` |
| Default (app code, tests mocking it) | plain `class` |

Mocking note: `final`/`sealed` types cannot be mocked outside the library; put a plain `abstract interface class` in front of anything you need to fake.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `The language version must be ≥3.10` | dot shorthand with old SDK floor | bump `sdk:` or write full name |
| Analyzer error on `.red` in `var` | no context type | annotate the variable |
| Switch not exhaustive after adding subtype | `default:` previously hid it | remove `default`, handle case |
| Old package fails on Dart 3 | `<3.0.0` upper bound | upgrade/replace; pub resolves per SDK |
| Macro tutorials do not compile | feature cancelled | use build_runner |

## Checklist

- [ ] `sdk:` floor matches the newest syntax used
- [ ] No `default:` on sealed/enum switches
- [ ] No experimental flags enabled without a team decision
