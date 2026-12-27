# Flutter code review checklists

Read when: reviewing a Flutter/Dart PR in depth (widgets, state, async, data, tests), or checking your own diff before reporting.
Targets: Flutter 3.50 / Dart 3.14, Riverpod 3. Use with the severity scale in SKILL.md.

## 1. Widgets and UI

| Check | Smell → comment |
|---|---|
| `build()` pure and cheap | network/DB/sort/format inside build → move to notifier or memoise |
| `const` where possible | missing `const` on static subtrees (`prefer_const_constructors`) |
| Widget classes over helper methods | `Widget _buildX()` returning big trees → extract class |
| Keys on dynamic lists | index keys / none for reorderable lists → `ValueKey(id)` |
| Layout constraints | `Row`/`Column` overflow risk, unbounded `ListView` in `Column`, hard-coded sizes → flexible/breakpoints |
| Theming | colors/text styles from `Theme.of(context)`/tokens, not literals |
| Text scale/RTL/locale | `EdgeInsetsDirectional`, `AlignmentDirectional`, no concatenated translated strings |
| Accessibility | `Semantics`/labels on icon buttons, tap target ≥48 dp, contrast, focus order |
| States | loading/empty/error/offline all rendered; retry action |
| Back/pop | `PopScope` for unsaved changes; no `WillPopScope` |
| Dialogs/snackbars after await | `context.mounted` checked |
| Platform adaptivity | large screens, foldables, keyboard, safe areas |

## 2. State and architecture

| Check | Smell |
|---|---|
| Single owner of state | same state in widget + provider + repository |
| Riverpod: `watch` in build, `read` in callbacks, `listen` for side effects | `read` in build; side effects in build |
| Providers not created in build; `autoDispose` default; `keepAlive` justified | leaking caches |
| `select` for partial watch | whole object watched for one field |
| Domain independent of Flutter | `package:flutter` imports in domain/data |
| Repository returns domain types/`Result`, not DTOs/`Response` | DTO leaks into UI |
| No business logic in widgets or `onPressed` bodies | long callbacks |
| Navigation via router; guards in redirect, not widgets | `Navigator.push` sprinkled with auth checks |

## 3. Async and lifecycle

- Every `await` followed by `context`/`setState` has a `mounted` guard.
- Futures awaited or `unawaited(...)` with a reason; `catchError` not swallowing; errors surface to UI state.
- Controllers/subscriptions/timers disposed; `ref.onDispose` for provider resources.
- Debounce/cancel on search; no overlapping submits (disable button/in-flight guard).
- Isolates only for measured heavy work, closures capture sendable data only.
- Streams: single subscription vs broadcast chosen intentionally; no `await for` in `initState`.

## 4. Data, errors, security

- JSON parsing tolerant (`nullable`, defaults); unknown enum values handled; model generated or tested.
- Errors typed and mapped once (repository/interceptor); user messages localised, no raw exception text, no stack traces in UI.
- Pagination, retries bounded, timeouts set, idempotency for POST retries.
- Tokens only in secure storage; no PII/tokens in logs; no secrets in code/`--dart-define`; HTTPS only; deep link params validated.
- New permissions justified: manifest + Info.plist strings + Data safety/privacy manifest.
- Dependencies: license, maintenance, size, platform support; no `dependency_overrides` without note.

## 5. Tests

| Check | Comment trigger |
|---|---|
| New behaviour has tests; bug fix has regression test | none |
| Assertions on outcomes not implementation | `verify(...)` of internals everywhere |
| Deterministic: fakes, fake time | `Future.delayed`, `DateTime.now()`, network in tests |
| Failure paths tested | only happy path |
| Goldens regenerated deliberately | blanket `--update-goldens` in the diff |
| Test deleted/weakened | demand justification |

## 6. Generated code, build and config

- `*.g.dart`/`*.freezed.dart` changes only via generator, in sync with sources (CI diff check).
- `pubspec.yaml`: version bump rules, SDK constraints, assets declared, no `any` constraints; `pubspec.lock` committed for apps.
- Native changes (`android/`, `ios/`): reviewed by someone who reads Gradle/Xcode; no accidental local paths, signing data or IDE files.
- Flavors/environments: no prod keys in dev configs; new env vars added to all `env/*.json` and CI.
- Lints: no blanket `// ignore_for_file`; new `ignore` has reason.

## 7. Performance quick scan

Rebuild scope, lazy lists, image sizing, work in `initState`, large JSON on UI isolate, unbounded caches, `Opacity`/`BackdropFilter` in lists. Ask for a measurement if the PR claims a perf gain.

## Comment style

State impact + fix, cite `path:line`; mark `nit:` for taste; propose code for non-obvious fixes; separate questions from demands. Approve when blockers/majors are resolved or explicitly deferred with a ticket.

## Pitfalls (reviewer errors)

| Symptom | Cause | Fix |
|---|---|---|
| Nit wars | style not automated | formatter/lints in CI, skip taste |
| Missed async bug | reviewed diff only | open the function; follow awaits |
| Approving green CI blindly | tests don't cover change | ask which test fails without the change |
| Big PR approved superficially | size | ask to split by layer/feature |

## Checklist

- [ ] Scope matches task; unrelated changes removed
- [ ] Async/lifecycle/disposal verified by reading, not assumed
- [ ] Tests prove the change; validation commands reported honestly
- [ ] Security/privacy and store-impacting changes flagged
