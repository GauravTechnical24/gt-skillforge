# Development Standards and Coding Rules

Read when: reviewing code against naming, widget, state and data rules.

## Naming

- Types: `UpperCamelCase` (`CustomerRepository`).
- Variables/functions: `lowerCamelCase` (`loadCustomers`).
- Files/directories: `snake_case.dart` and `snake_case/`.
- Constants: follow Dart style; use descriptive names rather than cryptic abbreviations.
- Booleans should read naturally: `isLoading`, `hasPermission`, `canSubmit`.
- Async methods should communicate action: `fetch`, `save`, `delete`, `sync`.

## Widget rules

1. Keep `build()` declarative and reasonably small.
2. Extract a widget when it has a meaningful responsibility, is reused, or improves readability.
3. Prefer `const` constructors when possible.
4. Avoid passing a large number of unrelated primitive parameters; group coherent state.
5. Do not make a generic widget with dozens of flags for unrelated layouts.
6. Do not store business data in widget fields unless it is genuinely local ephemeral UI state.
7. Dispose controllers, focus nodes, animation controllers, subscriptions, and other owned resources.
8. Avoid expensive parsing, sorting, filtering, or I/O in `build()`.
9. Support text scaling, screen sizes, keyboard insets, safe areas, and accessibility semantics.

## State rules

- State should be immutable snapshots.
- Keep state as close as practical to the feature that owns it.
- Share app-wide state only when multiple features truly need the same source of truth.
- Separate server state, local UI state, and form state conceptually.
- Represent loading/error/empty states explicitly.
- Avoid duplicate state copies that can drift out of sync.
- Prevent stale async responses from overwriting newer state when requests can overlap.
- Cancel/ignore work safely when a controller is disposed.

## Data rules

- Widgets never access database/API directly.
- Service wraps one external data source or coherent external capability.
- Repository owns mapping, caching, retry, synchronization, and source-of-truth policy.
- Keep DTOs separate from domain models when their shape/lifecycle differs.
- Validate external input at boundaries.
- Use typed failures or a consistent exception policy.
- Do not swallow errors silently.

## Reuse rules

Reuse a component when:
- The same behavior/visual treatment appears in multiple places.
- It has a stable semantic purpose.
- It can be configured without becoming a complicated flag-driven component.

Do not extract a one-line widget solely to reduce line count. Do not build a universal component before at least two real use cases reveal the common contract.

## Dependency rules

- Pin/resolve versions through package tooling; review lockfile changes.
- Check package publisher, maintenance, license, transitive dependencies, platform support, and recent compatibility.
- Prefer SDK functionality when it is sufficient.
- Avoid dependencies for trivial helpers.
- Do not import another package's private `lib/src` APIs.
- Use `dart pub outdated` as an audit input, not an instruction to blindly upgrade everything.

## Lint and format

- Use `dart format .`.
- Use `flutter analyze`.
- Start from current recommended Flutter/Dart lints and tune consciously.
- Treat new analyzer errors as blockers.
- Suppress a lint only with a narrow scope and documented reason.
- Do not run formatters on generated files if the generator owns their formatting unless required.

## Logging

- Use structured log levels.
- Never log passwords, access/refresh tokens, payment data, full personal records, or secrets.
- Redact identifiers and request bodies where appropriate.
- Include correlation/request IDs when useful.
- Disable verbose sensitive logs in release builds.
- Ensure crash reports comply with privacy and retention requirements.

## Code review checklist

- Is responsibility placed in the correct layer?
- Is the dependency direction valid?
- Is the state immutable and complete?
- Are loading, empty, error, offline, and retry paths handled?
- Are async races and duplicate submissions handled?
- Are inputs validated?
- Are resources disposed?
- Are security/privacy implications considered?
- Are tests meaningful and deterministic?
- Are package/API assumptions verified?
- Is the change smaller than a full rewrite?
