---
name: mobile-architecture
description: Use to choose or enforce app structure: feature-first layout, layer boundaries, state management, DI, navigation, error model, and ADRs.
---

# Architecture

Follow the repo's existing architecture first. Defaults below are for new code.

## Layout (feature-first)

```
lib/
  app/        bootstrap, router, theme, DI root
  core/       shared: network, storage, errors, utils, design system
  features/<name>/
    presentation/  screens, widgets, controllers (state holders)
    data/          repositories, services, DTOs, mappers
    domain/        entities, use cases (only if complexity/reuse needs it)
```
Native equivalents: Android packages per feature with ViewModel + repository (Hilt/Koin); iOS feature folders with `@Observable` models + repositories.

## Rules

- Dependencies point inward: UI → state holder → repository → service. Never the reverse.
- Services wrap one external system. Repositories own mapping, caching, sync and are the single source of truth. State holders own UI state and call repositories only.
- Features do not import each other's internals; share via `core/` or a public interface.
- Immutable state (sealed/freezed/records). Exhaustive handling of states.
- Constructor injection; one composition root. No service locators scattered in widgets.
- Typed errors (`Result<T>` or sealed failures), mapped once at the repository boundary; UI maps failures to messages.
- Navigation: declarative router (default `go_router`, verify the version), typed routes, auth redirect, deep links validated and never trusted.
- Prefer SDK features before packages. Record non-trivial choices in `docs/adr/NNNN-title.md` (`.ai/templates/adr.md` (if present)).

## State management defaults

Flutter: Riverpod 3 (`Notifier`/`AsyncNotifier`, `ref.watch` in build, `ref.read` in callbacks; legacy providers are in `legacy.dart`). Android: ViewModel + `StateFlow`, `collectAsStateWithLifecycle`. iOS: `@Observable` with Swift concurrency. If the project already uses Bloc, Provider or others, keep it.

## When asked to design

Output: boundaries, data flow diagram (text), state shape, error model, test strategy, risks.

Related skills: flutter-state (providers, Bloc), flutter-routing, flutter-networking, flutter-persistence, flutter-auth, flutter-theming, flutter-adaptive.

## References

| File | Read when |
|---|---|
| `references/architecture.md` | detailed layer rules, DTO/entity/UI state, DI, SOLID, ADR format |
| `references/examples.md` | Result type, repository contract, Riverpod, optimistic update, command pattern code |
| `references/development-standards.md` | naming, widget/state/data rules, review checklist |
| `references/feature-templates.md` | scaffolding a feature: tree plus domain/data/presentation/route code and tests |
| `references/modularization-and-boundaries.md` | splitting into packages/workspaces, enforcing imports, ADR practice |
| `references/error-handling-and-observability.md` | Failure model, global error hooks, logging, crash reporting, UI error mapping |
