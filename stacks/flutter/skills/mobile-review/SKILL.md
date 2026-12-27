---
name: mobile-review
description: Use to review a diff or plan a refactor: severity-ranked findings, scope control, honest validation status. Also run on your own diff before reporting.
---

# Code Review and Refactoring

## Order

1. **Scope**: does the diff match the task? Flag unrelated changes.
2. **Correctness**: logic, null/empty, async races, lifecycle, disposal, duplicate submits.
3. **Architecture**: layer direction, reuse, naming, placement; missing or excessive abstraction.
4. **UX states**: loading, error, empty, offline, rotate/fold, keyboard, back behavior.
5. **Security and privacy**: `mobile-security` checklist, logs without PII.
6. **Performance**: rebuild scope, list virtualization, main-thread work, image sizing.
7. **Tests**: new behavior covered, failure paths, deterministic.
8. **Style**: formatter and lints pass.

## Severity

blocker (bug, crash, data loss, security, broken contract) · major (likely bug, missing state or test) · minor (readability) · nit (preference; never block).

## Platform checks

- **Flutter/Dart:** `const` used; no work in `build()`; controllers/streams/timers disposed; `context.mounted` after `await`; Riverpod `watch` in build, `read` in callbacks, no provider creation in build; lists use builders; no new bundled `material`/`cupertino` imports if the project migrated to `material_ui`/`cupertino_ui`.
- **Android:** `collectAsStateWithLifecycle`; no main-thread blocking; manifest `exported`, permissions, foreground service types; adaptive layouts (orientation/resize locks ignored on large screens at targetSdk 37).
- **iOS:** scene lifecycle adopted; main-actor isolation; usage strings for every permission; no private API.

## Rules

- Separate definite bugs from preferences. Prefer the minimal safe fix; implement only within requested scope.
- Do not suppress warnings, add packages, or rewrite unrelated modules.
- Never report an unexecuted test as passing.

## Output

```
Verdict: <one sentence>
Blockers: [path:line] issue → fix
Majors / Minors:
Verified: commands run and results
```

## References

| File | Read when |
|---|---|
| `references/flutter-review-checklists.md` | deep review of widgets, state, async, data, tests, build config |
| `references/refactoring-playbook.md` | planning a refactor, strangler migrations, modularisation, cleanup |
