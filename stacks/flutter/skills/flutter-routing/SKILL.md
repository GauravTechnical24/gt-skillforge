---
name: flutter-routing
description: Use for Flutter navigation with go_router: route tables, typed routes, auth guards and redirects, shell/tab routes, deep and universal links, URL parameters, navigator keys, and testing routes.
---

# Flutter Routing (go_router)

Targets: go_router 18.x (18.2.1 seen 2026-12; needs Flutter ≥3.44), go_router_builder for typed routes. Keep the repo's router if it is not go_router.

## Quick rules

- Create the `GoRouter` once (in a provider or a top-level final), never inside `build`. Hot reload keeps it.
- URL is state: put ids/filters in path or query parameters, not in `extra`. `extra` is lost on web refresh and deep links.
- Use `context.go` to switch location (replaces stack), `context.push` to add a page and await a result, `context.pop(result)` to return.
- Auth: one top-level `redirect` driven by a `refreshListenable` bound to auth state. Redirect returns `null` for "no change". Guard against loops (never redirect to a location that redirects back).
- While auth is loading return a splash location, not login (prevents login flash).
- Preserve intended destination: `/login?from=<encoded location>`, then `context.go(from)` after login; validate `from` is an in-app path.
- Deep links are untrusted input: parse ids, validate, handle not-found with `errorBuilder`/redirect, never perform actions (delete, pay) from a link alone.
- Bottom/side navigation with preserved tab state: `StatefulShellRoute.indexedStack` + `navigationShell.goBranch`.
- Dialogs/bottom sheets over a shell: use `parentNavigatorKey: rootNavigatorKey` on routes that must cover the shell.
- Prefer typed routes (`GoRouteData`) for apps with >10 routes; use `name:` routes otherwise. No string literals scattered in widgets.
- Use `path` parameters for identity (`/notes/:id`), query for optional filters (`?tab=archived`).
- Keep route builders thin: read parameters, return a screen. Screens load data through providers by id.
- Verify Android App Links (`assetlinks.json`) and iOS Universal Links (`apple-app-site-association`) on real devices and via DevTools deep-link validator.
- Test routes with a router built from the same route list and `tester` navigation; assert redirects with each auth state.

## Decision table

| Need | Use |
|---|---|
| Few screens, no deep links | `Navigator` + `MaterialPageRoute` is fine |
| Deep links, web, auth redirects | go_router |
| Compile-time safe params | go_router_builder typed routes |
| Tabs with separate stacks | `StatefulShellRoute.indexedStack` |
| Persistent chrome, one stack | `ShellRoute` |
| Modal flows returning a value | `context.push<T>` / `showModalBottomSheet` |
| Custom transitions | `pageBuilder` + `CustomTransitionPage` |
| Nested stacks per feature module | sub-routes in `routes: [...]` of parent `GoRoute` |

## Commands

```
flutter pub add go_router
flutter pub add dev:go_router_builder dev:build_runner
dart run build_runner build --delete-conflicting-outputs
adb shell am start -a android.intent.action.VIEW -d "https://example.com/notes/42" com.example.app
xcrun simctl openurl booted "https://example.com/notes/42"
```

## References

| File | Read when |
|---|---|
| `references/go-router-setup.md` | writing the route table, provider-based router, parameters, errors, transitions, observers, web URLs |
| `references/guards-and-deeplinks.md` | auth redirects, onboarding gates, Android/iOS link setup, link testing, push-to-route, security |
| `references/shell-and-typed-routes.md` | tabs/shell, nested navigators, go_router_builder typed routes, results, back handling, predictive back |
