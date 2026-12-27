# Refactoring and migration playbook (Flutter)

Read when: planning a refactor (state management swap, layer extraction, modularisation, null-safety/lint cleanup, deprecation removal) and keeping it reviewable and safe.
Targets: Dart 3.14, Flutter 3.50. Tools: `dart fix`, `flutter analyze`, IDE refactors.

## Principles

1. Characterise before changing: add tests (or goldens) pinning current behaviour.
2. One kind of change per PR: move, rename, behaviour change, dependency upgrade: never mixed.
3. Keep the app shippable after each step (strangler pattern, feature flags).
4. Mechanical first (`dart fix --apply`, format, imports), semantic second.
5. Measure the goal: fewer `ignore`s, analyzer warnings to zero, build time, coverage of a layer, cycle count.

## Refactor catalogue

| Goal | Steps |
|---|---|
| Extract widget | select subtree → "Extract Widget" → pass minimal params → add `const` → move to own file under feature |
| Move logic out of widget | write a notifier/controller with the same behaviour → test it → widget calls it → delete inline logic |
| Introduce repository | interface in domain → implement over existing service → switch callers one by one → delete direct service use |
| Replace `setState`/Provider/BLoC with Riverpod | adapter provider exposing old state → migrate screens one feature at a time → remove old package last |
| Introduce `Result`/typed failures | add sealed `Failure` + `Result` → convert repository returns → map in UI → remove try/catch from widgets |
| Split big file/class | extract by responsibility, keep public API, `export` from the old path temporarily |
| Feature-first restructure | move files with IDE (updates imports) per feature, then enforce boundaries with lints/`import_lint` (verify) |
| Modularise (packages/) | extract leaf packages first (core, design system, domain), then data, then features; path dependencies + pub workspaces (Dart ≥3.6, verify); CI runs per-package tests |
| Remove deprecated API | `flutter analyze` filter `deprecated_member_use`; `dart fix --apply`; manual for non-fixable |
| Replace package | adapter interface → both impls → switch → delete; keep tests identical |
| Migrate JSON models to codegen | one model at a time, keep golden JSON fixtures as tests |

## Safety net

- Run `dart analyze --fatal-infos`, tests, and one integration journey after every step.
- Use `git mv` and commit moves separately to preserve history (`git log --follow`).
- For UI: golden tests or screenshot comparison before/after must match (no pixel diffs).
- For data: migration tests on a v(N-1) database; never change a Drift/SQLite schema without a migration.
- For public packages: deprecate (`@Deprecated('use X')`) one release before removal.

## Strangler pattern for state/DI swaps

```dart
// Step 1: bridge old BLoC to new provider so both worlds observe one source of truth
final cartProvider = StreamProvider<Cart>((ref) => ref.watch(legacyCartBlocProvider).stream);
// Step 2: new screens use cartProvider; Step 3: migrate old screens; Step 4: delete bloc
```

## Large-scale mechanical changes

`dart fix --apply` for lints with fixes; `grep -rl` + `sed`/`perl -pi` for renames (review with `git diff --stat`); IDE "Rename" for symbols; custom codemods via `analyzer` scripts only for repeated patterns (verify cost). Always run formatter after.

## Dead code and dependency cleanup

| Task | Tool |
|---|---|
| Unused files/exports | `dart pub global run dart_code_linter:metrics check-unused-files lib` (verify maintained fork: `dart_code_linter`) |
| Unused dependencies | `dependency_validator` or manual `flutter pub deps` + grep |
| Unused assets | script comparing `pubspec` assets and code references |
| Unused l10n keys | scan ARB keys vs usage |
| Analyzer | `unused_element`, `unused_import`, `unreachable_from_main` (lint, verify) |

## When not to refactor

During a release freeze, without tests/characterisation, when the benefit is stylistic only, or when the area is scheduled for removal.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Refactor PR 3,000 lines | mixed concerns | split into move/rename/behaviour PRs |
| Regressions after "pure" move | hidden side effects (initialisation order, singletons) | tests for startup, provider overrides |
| Import cycles after modularising | shared code in features | extract to core package |
| Perf drop after extracting widgets | lost `const`/keys | audit rebuilds |
| Golden mass diffs | theme change slipped in | separate PR |

## Checklist

- [ ] Characterisation tests exist before the first edit
- [ ] Each commit builds, analyzes and passes tests
- [ ] No behaviour change mixed into moves
- [ ] Old API deprecated or removed intentionally, call sites counted
