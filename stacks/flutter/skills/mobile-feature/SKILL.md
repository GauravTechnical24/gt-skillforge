---
name: mobile-feature
description: Use to build a mobile feature end to end from a request or the feature prompt: inspect, plan, implement a vertical slice, test, report.
---

# Feature Development

Input: a request shaped like `.ai/templates/feature-prompt.md` (if present) (copy it, fill it, paste it). Large or ambiguous features: write `.ai/templates/feature-spec.md` (if present) first.

## 1. Intake

Confirm objective, acceptance criteria, constraints, contracts that must not change. If criteria are missing, propose them. Continue unless the choice is risky.

## 2. Inspect

Find the module, a similar existing feature (copy its pattern), shared components, providers/ViewModels, routes, API clients. Note files likely to change.

## 3. Plan (required if > 3 files or a new dependency)

Use `.ai/templates/implementation-plan.md` (if present): files, data flow, state shape, tests, risks, "not doing". Wait for approval.

## 4. Implement in thin layers, tests alongside

1. Model/DTO and mapping; service contract; repository (source of truth). See `mobile-data`.
2. Immutable state + controller/ViewModel/notifier with loading, success, empty, error, offline/pending. See `mobile-architecture`.
3. UI reusing existing components; adaptive and accessible. See `mobile-ui`.
4. Routes, deep links, permissions (least privilege), localized strings.
5. Unit tests (logic, mappers, state), repository tests with fakes, widget/UI tests per state.

## Rules

- No HTTP/SQL/permissions/navigation side effects in widgets or in `build()`.
- Business rules live in domain or repository code, not in widgets.
- Domain/use-case layer only when complexity or reuse justifies it.
- Inject dependencies; avoid hidden singletons. No speculative abstractions.
- Guard against duplicate submissions and stale async responses.

## 5. Validate and report

Run `mobile-test` checks, then verify each acceptance criterion. Report:

```
Done: <one line>
Files: <list>
Criteria: ✔/✘ each
Checks: <commands + results>
Not verified / follow-ups:
```

Skills by step: flutter-state, flutter-routing, flutter-forms, flutter-networking, flutter-persistence, flutter-auth, flutter-push as the feature requires.

## References

| File | Read when |
|---|---|
| `references/worked-example-favorites.md` | a complete vertical slice with optimistic update and tests |
| `references/definition-of-done.md` | DoD table, state matrix, PR template, review heuristics |
