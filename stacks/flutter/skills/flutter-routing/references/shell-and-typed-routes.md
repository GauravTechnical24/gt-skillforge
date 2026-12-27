# Shell routes, nested navigation and typed routes

Read when: building tab/rail navigation with per-tab stacks, overlaying routes above a shell, using go_router_builder, returning results, or handling back/predictive back.
Targets: go_router 18.x, go_router_builder (verify version), Flutter 3.50.

## ShellRoute vs StatefulShellRoute

| | `ShellRoute` | `StatefulShellRoute.indexedStack` |
|---|---|---|
| Stacks | one shared navigator | one navigator per branch, state preserved |
| Use | persistent app bar/drawer around pages | bottom bar / rail with independent tabs |
| Tab switch | `go` | `shell.goBranch(i)` |

```dart
class HomeShell extends StatelessWidget {
  const HomeShell({super.key, required this.shell});
  final StatefulNavigationShell shell;

  @override
  Widget build(BuildContext context) {
    void select(int i) => shell.goBranch(i, initialLocation: i == shell.currentIndex);  // re-tap → pop to root of tab
    return AdaptiveScaffold(                       // see adaptive skill: bar / rail by window class
      selectedIndex: shell.currentIndex,
      onSelected: select,
      destinations: const [/* NavigationDestination(icon, label) ... */],
      body: shell,
    );
  }
}
```
`indexedStack` keeps all branches alive (memory); for heavy tabs use `StatefulShellRoute(navigatorContainerBuilder:)` to lazily build/animate (verify API) .

## Cover the shell

Routes that should hide the bottom bar (full-screen editor, camera, login): give `parentNavigatorKey: rootNavigatorKey` (declared on `GoRouter(navigatorKey:)`). Routes inside a branch use the branch navigator by default. Give branches `navigatorKey` only if you need to pop them imperatively.

## Nested sub-routes

```dart
GoRoute(path: '/orders', builder: ..., routes: [
  GoRoute(path: ':id', builder: ..., routes: [
    GoRoute(path: 'receipt', builder: ...),        // /orders/42/receipt
  ]),
]);
```
Child path has no leading slash. Absolute child paths need a leading `/` only on top-level routes.

## Typed routes (go_router_builder)

```dart
part 'routes.g.dart';

@TypedGoRoute<HomeRoute>(path: '/', routes: [
  TypedGoRoute<NoteRoute>(path: 'notes/:id'),
])
class HomeRoute extends GoRouteData with _$HomeRoute {
  const HomeRoute();
  @override Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}

class NoteRoute extends GoRouteData with _$NoteRoute {
  const NoteRoute({required this.id, this.edit = false});
  final int id;            // parsed from path (int/enum/bool/DateTime/Uri supported)
  final bool edit;         // query parameter (not in path) → ?edit=true
  @override Widget build(BuildContext context, GoRouterState state) => NoteScreen(id: id, edit: edit);
}

// usage
const NoteRoute(id: 42).go(context);
final saved = await const NoteRoute(id: 42, edit: true).push<bool>(context);
final router = GoRouter(routes: $appRoutes);   // generated list name: $appRoutes
```
- Shell: `@TypedStatefulShellRoute<HomeShellData>(branches: [TypedStatefulShellBranch<HomeBranch>(routes: [...])])`, class extends `StatefulShellRouteData` with `builder(context, state, navigationShell)`. `@TypedShellRoute` similarly.
- Redirect: override `FutureOr<String?> redirect(BuildContext, GoRouterState)` on the data class.
- Extra: `final Object? $extra;` constructor param named `$extra`.
- Custom transitions: override `buildPage` returning `CustomTransitionPage`.
- Run `dart run build_runner build -d`; commit or generate in CI consistently with the rest of the repo.

## Results and modals

```dart
final ok = await context.push<bool>('/confirm');     // pop with context.pop(true)
final picked = await showModalBottomSheet<Item>(context: context, builder: ...);
```
Route-based dialogs: `DialogPage`/`CustomTransitionPage(opaque: false, barrierDismissible: true)` when the dialog must be deep-linkable.

## Back button and predictive back

- Android 13+ predictive back needs `android:enableOnBackInvokedCallback="true"` in the manifest (default in new templates; verify) and `PredictiveBackPageTransitionsBuilder` in `pageTransitionsTheme`.
- Intercept back: `PopScope(canPop: false, onPopInvokedWithResult: (didPop, result) { if (!didPop) confirmDiscard(context); })`. `WillPopScope` is removed/deprecated.
- Root of a shell tab: back should go to first tab or exit. Implement by `PopScope` in `HomeShell` that calls `shell.goBranch(0)` when `currentIndex != 0`.
- `context.canPop()` before `pop` in reusable widgets.

## Multi-module / large apps

Each feature exports `List<RouteBase> featureRoutes` (or `RouteBase` list function taking dependencies); the app composes them:
```dart
final appRoutes = [...authRoutes, shell(branches: [...homeBranch, ...ordersBranch]), ...settingsRoutes];
```
Features navigate via a thin `AppRoutes` facade or typed route classes exported from a shared `core/navigation`; do not import another feature's screens.

## State restoration (optional)

`MaterialApp.router(restorationScopeId: 'app')`; give routes `restorationId` through pages; verify support in your go_router version before relying on it.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Bottom bar visible on full-screen route | missing `parentNavigatorKey` | root navigator key |
| Tab state reset on switch | used `ShellRoute` or `go` to a path | `StatefulShellRoute` + `goBranch` |
| Builder error "no `$appRoutes`" | generator not run / `part` missing | run build_runner; check `part 'x.g.dart'` |
| `pop` does nothing in tab root | nothing to pop | `canPop` guard, or `go` home |
| Hero animation fails across shell | different navigators | place hero routes in same navigator or skip |
| Android back closes app from tab 2 | no `PopScope` in shell | route back to branch 0 |
| Typed `extra` crashes on restore | extra not serializable | avoid `$extra`; use params |

## Checklist

- [ ] Every tab has a stable branch and initial route
- [ ] Full-screen routes use root key
- [ ] Back behavior tested on Android (gesture and button) and iOS swipe
- [ ] Typed routes regenerated in CI check
- [ ] No cross-feature screen imports
