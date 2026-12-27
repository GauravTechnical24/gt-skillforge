# Modularization, boundaries and ADRs

Read when: the app grows past ~10 features, several teams/apps share code, build/analyze times degrade, or boundaries need enforcement.
Targets: Dart 3.14 workspaces (pub workspaces, `resolution: workspace`), Flutter 3.50. Melos/tooling versions: verify.

## When to split

| Signal | Action |
|---|---|
| Analyzer/build_runner >60 s | move generated-code heavy parts (api client, db) into packages |
| Two apps share code | `packages/` shared libs |
| Features owned by separate teams | feature packages with explicit public API |
| Strict layering violations recurring | package boundaries (compiler-enforced via `pubspec` deps) |
Do not start modular. Begin single package with folder discipline; extract when the signal appears.

## Layout (workspace)

```
repo/
  pubspec.yaml                  # workspace: [apps/app, packages/*]
  apps/app/                     # composition root: main, router, DI wiring, flavors
  packages/
    core/                       # errors (Failure), result, logging, utils
    design_system/              # theme, tokens, components
    api_client/                 # dio setup, generated DTOs
    local_db/                   # drift database + DAOs
    features/notes/ …           # each: lib/notes.dart (public), lib/src/** (private)
```
`pubspec.yaml` root (Dart ≥3.6):
```yaml
name: workspace
environment: { sdk: ^3.14.0 }
workspace: [apps/app, packages/core, packages/design_system, packages/api_client, packages/features/notes]
```
Members: `resolution: workspace`. One `pubspec.lock` at root; `flutter pub get` once. Melos (verify) adds scripts (`melos run test`), versioning and filtered runs.

## Dependency rules

```
app → features → (domain/data of features) → core, design_system, api_client, local_db
features ✗→ other features      (communicate via interfaces in core, or via app-level routes)
core ✗→ anything above
```
Public API via a single barrel `lib/notes.dart` exporting routes, domain types, provider overrides; everything else in `lib/src/` (`implementation_imports` lint warns about `package:x/src/...`).

## Cross-feature communication

| Need | Pattern |
|---|---|
| Navigate to another feature | typed route/`AppRoutes` constants in `core`, or callback injected at app level |
| Use another feature's data | depend on its `domain` interface exported from `core`/shared domain package; implemented elsewhere, wired in app |
| Events (logout, theme change) | app-level provider/stream in `core` |
| Shared entity (User) | `core/domain` or `shared_domain` package |

## Enforcing boundaries without packages

Single-package repos: add a CI check.
```
# fail if a feature imports another feature's data/presentation
! grep -RnE "features/(\w+)/(data|presentation)" lib/features --include=*.dart | \
  awk -F: '{print $0}' | grep -vE "features/(\w+)/.*import.*features/\1/"
```
Or `import_lint`/`dart_code_linter`/custom_lint rules (verify). Also forbid `package:dio` imports outside `data/` and `core/networking`, `package:flutter` imports inside `domain/`:
```
grep -Rn "package:flutter" lib/features/*/domain && exit 1
```

## Flavors and entrypoints

`main_dev.dart`, `main_stg.dart`, `main_prod.dart` each call `bootstrap(Config.dev())`; config object injected via provider override; never `if (kDebugMode)` for environment logic.

## ADR practice

`docs/adr/NNNN-title.md`:
```
# NNNN Title
Status: proposed | accepted | superseded by NNNN
Context: forces, constraints
Decision: what we do
Consequences: positive, negative, follow-ups
```
Write an ADR for: state management, routing, persistence engine, backend contract style, modularization, flavor strategy, auth provider. Link from README. Keep under one page.

## Migration path from single package

1. Make folders mirror future packages; remove cross-feature imports.
2. Extract `core`, then `design_system`, then data infra (`api_client`, `local_db`).
3. Extract leaf features first (no dependents), then others.
4. Move tests with code; keep CI matrix per package (`flutter test` in each with changed-files detection).
5. Measure analyze/build time before and after.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Version conflicts per package | no workspace | pub workspace, shared constraints |
| Generated files duplicated | build_runner at root | run per package with `build.yaml` scoped |
| Circular package deps | shared type in wrong package | extract `shared_domain` |
| Provider overrides missing at runtime | feature expects app wiring | feature exports `overrides` list; app composes |
| Slow CI | all tests every PR | affected-package detection |

## Checklist

- [ ] Public API per feature/package; `src/` private
- [ ] Dependency direction checked in CI
- [ ] Composition root only in app
- [ ] ADRs for each cross-cutting decision
- [ ] Extraction driven by measured pain
