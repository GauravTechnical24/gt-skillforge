---
name: mobile-test
description: Use to write or run unit, widget/UI and integration tests, and the validation gate (format, analyze, test, build) before calling work done.
---

# Testing and Validation

## What to test per change

- New logic: unit tests incl. edge and failure paths.
- New screen: tests per state (loading, empty, error, success, offline).
- Bug fix: a regression test that fails before the fix.
- Auth, payment, sync, data loss: at least one integration test.
- Rank by risk: money, auth, data loss, sync, critical journeys first.

## Quality rules

Deterministic (no real network, clock or unseeded random; use fakes and fake timers). One behavior per test. Assert observable results, not implementation details. Never retry-loop a flaky test into passing. Coverage is a signal, not a goal.

## By platform

- **Flutter:** `testWidgets` + `pumpWidget`, explicit `pump(duration)` over `pumpAndSettle`; Riverpod `ProviderContainer(overrides:)`; fakes or `mocktail`; `integration_test`; goldens only for design-system pieces (`--update-goldens` only on intended visual change). Template: `.ai/templates/feature_test_template.dart` (if present).
- **Android:** JUnit + MockK/Turbine; Compose `createComposeRule()` (v2 test APIs are default since Compose 1.11, so coroutines wait for the clock); Robolectric for fast UI tests. Run on min SDK, API 36, API 37, one large-screen/foldable emulator.
- **iOS:** Swift Testing (`@Test`, `#expect`) for unit; XCUITest for UI; test Dynamic Type and dark mode; run iPad multitasking sizes.

## Validation gate (narrowest first)

1. Format: `dart format --output=none --set-exit-if-changed .`
2. Analyze: `flutter analyze` / `./gradlew lint` / Xcode analyzer
3. Unit + widget tests for touched areas, then the full suite
4. Debug build on each affected platform; release build if build config, native code, obfuscation or dependencies changed
5. Integration tests for affected journeys
6. Manual: acceptance criteria, rotation/resize/fold, offline, permission denied, dark mode, 200% text
7. Diff review with `mobile-review`

## Rules

- Never claim success without running it. Say exactly what ran.
- A pre-existing failing test: confirm on the base commit, report it, do not hide it.
- Do not edit or delete a test to pass unless the requirement changed (explain).
- Environment limits (no simulator, no device) go under "Not verified".

Report with `.ai/templates/validation-report.md` (if present).

## References

| File | Read when |
|---|---|
| `references/testing-quality.md` | scenario list, CI gate, release checklist |
| `references/widget-testing.md` | `testWidgets`, pump timing, finders, fakes, channel stubs |
| `references/golden-integration-patrol.md` | goldens, `integration_test`, Patrol, device farms, flakes |
| `references/mocking-coverage-ci.md` | coverage, tags, fixtures, builders, CI test job |
