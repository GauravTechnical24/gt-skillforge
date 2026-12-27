# Risk catalog and upgrade/plan template

Read when: turning discovery facts into severity-ranked findings, an ordered upgrade path, and a feature plan.
Targets: Flutter 3.50 / Dart 3.14 era (Android 17, iOS 27, Play targetSdk 36 required since 2026-08-31; verify dates against current Play and Apple pages before quoting).

## Severity scale

| Level | Meaning | Examples |
|---|---|---|
| Blocker | store rejection, data loss, security breach, cannot build | secrets in repo, cleartext prod traffic, build on unsupported toolchain, Play target API unmet |
| High | likely user-visible failure or compliance gap | no account deletion, orientation locks on large screens, tokens in prefs, no crash reporting |
| Medium | maintainability/performance debt | god widgets, no tests for data layer, deprecated Material imports, unpinned Flutter |
| Low | polish | inconsistent naming, unused deps |

## Catalog (symptom → severity → remedy)

| Finding | Sev | Remedy |
|---|---|---|
| Secrets/keys in source or git history | Blocker | rotate, remove, move server-side; scan history |
| `usesCleartextTraffic`/ATS disabled in release | Blocker | HTTPS only; dev flavor exception |
| Tokens in shared_preferences | High | secure storage + migration |
| Android targetSdk below Play requirement | Blocker | bump, test behavior changes |
| AGP/Gradle below Flutter 3.50 minimums | Blocker (for upgrade) | follow migration reference |
| iOS UIScene lifecycle missing | High | migrate per Flutter guide |
| Orientation/resizability locks | High (Android 17 ≥600dp ignores) | remove, build adaptive |
| Bundled Material/Cupertino imports | Medium | `dart fix --apply --code=migrate_design_widgets` |
| `StateProvider`/`StateNotifier` legacy in Riverpod 3 | Medium | migrate gradually |
| Business logic in widgets | Medium | extract controllers/repositories |
| HTTP clients created ad hoc | Medium | single DI client, error mapping |
| No error hooks/crash reporting | High | bootstrap hooks, Sentry/Crashlytics |
| No CI or CI without analyze/test | High | add pipeline |
| Hard-coded strings | Medium | ARB l10n |
| Hard-coded colors/sizes | Medium | tokens/theme |
| Abandoned packages (no release >12 mo, no Dart 3.14/AGP 9) | Medium–High | replace/fork plan |
| `print` in prod, PII in logs | Medium–High | logger with redaction |
| Unbounded lists w/o builders | Medium | slivers/builders |
| No migrations for local DB | High | schema versioning and tests |
| Missing account deletion / privacy disclosures | High | implement; update store forms |
| Large files >500 lines | Low–Medium | split |
| No tests for repositories | Medium | add fakes-based tests |

## Upgrade path template

```
1. Safety net: CI with analyze+test; pin Flutter version (FVM/CI); tag current release.
2. Quick wins: dart fix, remove unused deps, secrets rotation, logging hooks.
3. Toolchain: Flutter → 3.50, AGP/Gradle/KGP/JDK, iOS SwiftPM/UIScene (risk: plugin incompat; mitigation: per-plugin upgrade branch).
4. Libraries: state (Riverpod 3), router, networking, generators (one family per PR).
5. Architecture hotspots: extract repositories for top-3 screens by churn.
6. UX compliance: adaptive layouts, accessibility, localization.
7. Release hardening: security, perf, store checklists.
Each step: scope, risk (L/M/H), effort (S/M/L), verification command, rollback.
```

## Feature plan template (output after discovery)

```
Goal / acceptance criteria:
Approach (2-3 sentences) + alternatives rejected:
Files (new/edit): path → purpose
Data flow (text diagram): UI → controller → repository → service
State shape: sealed states + events
Contracts touched: (none | endpoint/schema; owner sign-off needed)
Dependencies: (none | package, rationale, maintenance check)
Tests: unit / repository / widget / integration
Risks and mitigations:
Not doing:
Open questions:
```
Ask for approval when >3 files, new dependency, contract change, or irreversible migration.

## Questions worth asking (only if not answerable from files)

Target OS floor and store regions; offline requirement; backend owner and contract stability; auth provider; compliance (GDPR, payments, health); release cadence; existing design system/Figma; analytics/crash vendors already contracted.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Report is a wall of text | no ranking | top-N by severity, link details |
| Findings without evidence | memory-based | file:line and command output |
| Plan ignores toolchain debt | feature-only focus | include blockers first |
| Dates asserted from memory | policy changed | verify on official pages |

## Checklist

- [ ] Findings ranked, each with evidence and remedy
- [ ] Upgrade path ordered with risk/effort/verification
- [ ] Plan includes "not doing" and open questions
- [ ] Policy dates verified or marked (verify)
