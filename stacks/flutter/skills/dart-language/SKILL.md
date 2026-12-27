---
name: dart-language
description: Use when writing or reviewing Dart 3 code: null safety, sealed classes, records, patterns, extension types, immutability, error modelling, collections, lints.
---

# Dart language (Dart 3.x)

Check `environment: sdk:` in `pubspec.yaml` first; use only features that the constraint allows.

## Always

- No `!` unless a comment names the invariant. Prefer `?.`, `??`, patterns (`if (x case final v?)`), early return.
- No `dynamic`, no `as` casts outside one JSON-decoding layer. Type every public API.
- Model closed sets as `sealed class` or `enum` and handle them with exhaustive `switch`; never add a `default:` that hides new cases.
- Prefer `final` fields, `const` constructors, immutable value objects; copy with `copyWith`.
- Return typed failures (sealed `Result`) from repositories; throw only for programmer errors.
- Use `Future<void>` never `void` for async APIs; no `async` on functions that do not `await`.
- Collection `if`/`for`/spread over imperative building. `List<T>.unmodifiable` at API boundaries.

## Verify

```
dart analyze --fatal-infos
dart format --output=none --set-exit-if-changed .
dart test
```
- Never write macro code: macros are paused indefinitely. Use build_runner generators.
- Wrap ids and units in extension types; validate once at the boundary.

## References

| File | Read when |
|---|---|
| `references/types-null-safety.md` | null safety, `late`, type promotion, collections |
| `references/patterns-sealed.md` | sealed state, records, pattern matching |
| `references/errors-lints.md` | Result types, exceptions, lints, style |
| `references/language-evolution.md` | which syntax the SDK floor allows, dot shorthands, modifiers, macros status |
| `references/extension-types-generics.md` | typed ids, JSON views, generics, extensions |
| `references/codegen-build-runner.md` | freezed, json_serializable, build_runner setup and failures |
