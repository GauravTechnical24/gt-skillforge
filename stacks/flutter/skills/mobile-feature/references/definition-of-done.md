# Definition of done, state matrix and PR template

Read when: finishing a feature, reviewing someone else's, or writing the final report; use as the gate before saying "done".
Targets: Flutter 3.50 apps; commands assume the project's CI mirrors them.

## Feature DoD

| Area | Done means |
|---|---|
| Behavior | every acceptance criterion demonstrated (test or manual steps listed) |
| States | loading, empty, data, error+retry, offline/pending, disabled, permission denied (if relevant) |
| Architecture | layering respected; no I/O in widgets/`build`; no cross-feature internal imports; DI via providers |
| Data | DTO/entity separated; failures typed; retries only idempotent; no contract changes without sign-off |
| Concurrency | double-submit guarded; stale responses ignored; cancellation on dispose; `mounted` checks |
| UI | theme tokens only; adaptive at compact/medium/expanded; no overflow at 200% text; RTL safe |
| Accessibility | labels/roles, 48dp targets, contrast, focus order, announcements for async results |
| Localization | zero hard-coded strings; plurals; formats via intl |
| Security/privacy | no secrets/PII in logs, payloads, URLs; permissions least privilege; deep links validated |
| Tests | unit (logic, mappers), repository (fakes), widget per state; regression test for each fixed bug |
| Quality gates | `dart format`, `flutter analyze --fatal-infos`, `flutter test` green; no new lint ignores without reason |
| Observability | meaningful log/crash breadcrumbs; analytics events if specified |
| Docs | README/ADR/CHANGELOG updated when behavior or decisions changed |

## State matrix (fill per screen)

| State | Trigger | UI | Test |
|---|---|---|---|
| Loading first | initial fetch | skeleton | ✔/✘ |
| Loading refresh | pull-to-refresh | data + indicator | |
| Empty | no results | illustration + action | |
| Data | success | content | |
| Partial/stale | cached + refresh failed | data + banner | |
| Error (retryable) | network/5xx | message + retry | |
| Error (blocking) | 403/404 | explanation + back | |
| Offline | no network | banner, queued actions | |
| Pending action | submit in progress | disabled controls + progress | |
| Success feedback | action done | snackbar/navigation | |
| Permission denied | OS permission | rationale + settings link | |

## Manual verification script (record in report)

1. Fresh install; first-run path. 2. Happy path. 3. Airplane mode mid-action; recover. 4. Kill app during pending action; relaunch. 5. Rotate/resize/fold if screen is adaptive. 6. Font scale max + dark mode. 7. TalkBack/VoiceOver on primary action. 8. Logout/login as another user (data isolation).

## Commands

```
dart format --output=none --set-exit-if-changed .
flutter analyze --fatal-infos
flutter test --coverage
dart run build_runner build --delete-conflicting-outputs   # if generators used; then git diff --exit-code
flutter build apk --debug                                   # smoke compile
```

## PR template

```
## What / why
<one paragraph, link to request/issue>

## Changes
- data: …  - domain: …  - presentation: …  - routes: …

## Screens / states
<screenshots or recordings: compact + expanded, light + dark>

## Testing
- Automated: <suites + counts>
- Manual: <script items run, device/OS>

## Risks / rollout
<migrations, flags, backend dependency, rollback>

## Checklist
- [ ] DoD table reviewed   - [ ] No contract changes   - [ ] Strings localized   - [ ] a11y checked
```

## Review heuristics (what to scan first)

| Smell | Ask |
|---|---|
| `setState` + `await` | mounted check? disposed resources? |
| `ref.read` in `build` | should this be `watch`? |
| `catch (e) {}` | where does the failure surface? |
| Magic numbers/colors | tokens? |
| New package | justified, maintained, license, size, alternatives in SDK? |
| Large widget file (>300 lines) | split view/controller |
| Missing tests for failure paths | add |
| `Future` not awaited | `unawaited` intentional? |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "Done" but fails on device | only unit tests run | smoke on emulator, list unverified |
| Reports claim ✔ without evidence | no commands run | paste command + result |
| Scope creep | no "not doing" list | record and defer |
| Flaky tests merged | timing sleeps | `pump(Duration)`/fake clock |

## Checklist

- [ ] Every acceptance criterion mapped to evidence
- [ ] State matrix complete
- [ ] Gates green, results quoted in report
- [ ] Unverified items and follow-ups listed explicitly
