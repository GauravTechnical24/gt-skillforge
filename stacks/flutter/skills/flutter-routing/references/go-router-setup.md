# go_router setup and route table

Read when: creating or restructuring the router, wiring it to Riverpod, handling parameters, errors, transitions, observers.
Targets: go_router 18.x (verify with `flutter pub add go_router`), Flutter 3.50, Riverpod 3. Imports for widgets assume `material_ui` (3.50); older apps use `package:flutter/material.dart`.

## Router as a provider

```dart
final rootNavigatorKey = GlobalKey<NavigatorState>(debugLabel: 'root');

final routerProvider = Provider<GoRouter>((ref) {
  final auth = ValueNotifier<AuthState>(ref.read(authProvider));
  ref.listen<AuthState>(authProvider, (_, next) => auth.value = next);   // notifies router
  ref.onDispose(auth.dispose);

  final router = GoRouter(
    navigatorKey: rootNavigatorKey,
    initialLocation: '/',
    debugLogDiagnostics: kDebugMode,
    refreshListenable: auth,
    redirect: (context, state) => authRedirect(auth.value, state),
    routes: appRoutes,
    errorBuilder: (context, state) => NotFoundScreen(uri: state.uri),
    observers: [ref.watch(routeObserverProvider)],
  );
  ref.onDispose(router.dispose);
  return router;
});

class App extends ConsumerWidget {
  const App({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) => MaterialApp.router(
        routerConfig: ref.watch(routerProvider),
        theme: lightTheme, darkTheme: darkTheme,
        localizationsDelegates: AppLocalizations.localizationsDelegates,
        supportedLocales: AppLocalizations.supportedLocales,
      );
}
```
Do not `ref.watch(authProvider)` inside the router provider body: that would rebuild the router and reset navigation. Use `refreshListenable`.

## Route table

```dart
final appRoutes = <RouteBase>[
  GoRoute(path: '/splash', name: 'splash', builder: (_, __) => const SplashScreen()),
  GoRoute(path: '/login', name: 'login',
      builder: (_, s) => LoginScreen(from: s.uri.queryParameters['from'])),
  StatefulShellRoute.indexedStack(
    builder: (context, state, shell) => HomeShell(shell: shell),
    branches: [
      StatefulShellBranch(routes: [
        GoRoute(path: '/', name: 'home', builder: (_, __) => const HomeScreen(), routes: [
          GoRoute(path: 'notes/:id', name: 'note',
              builder: (_, s) => NoteScreen(id: s.pathParameters['id']!)),
        ]),
      ]),
      StatefulShellBranch(routes: [
        GoRoute(path: '/search', name: 'search', builder: (_, s) =>
            SearchScreen(initialQuery: s.uri.queryParameters['q'])),
      ]),
    ],
  ),
  GoRoute(path: '/settings', parentNavigatorKey: rootNavigatorKey,
      builder: (_, __) => const SettingsScreen()),
];
```

## Navigation calls

| Call | Effect |
|---|---|
| `context.go('/notes/42')` | replace stack with matching location (sub-route stack is built from path) |
| `context.goNamed('note', pathParameters: {'id': '42'}, queryParameters: {'ref': 'push'})` | same by name |
| `context.push<Result>('/edit/42')` | add on top; `await` result |
| `context.pop(result)` | return; `context.canPop()` guards root |
| `context.replace(...)` / `pushReplacement` | swap top |
| `context.pushNamed` | named push |
| `GoRouter.of(context).refresh()` | re-run redirects |
`go` to a sub-route (`/notes/42`) builds parent `/` below it so back works. Use `push` for modal-like detail from anywhere.

## Parameters

| Data | Where | Read |
|---|---|---|
| identity | path `:id` | `state.pathParameters['id']` (String; parse and validate) |
| filters, paging, tab | query | `state.uri.queryParameters`, `queryParametersAll` |
| large/object data | do not pass; pass id and load | `state.extra` only for non-critical hints (dies on refresh) |
Encode values: `Uri(path: '/search', queryParameters: {'q': text}).toString()`. Validate parse: `int.tryParse(id) ?? redirect to not-found`.

## Per-route redirect and errors

```dart
GoRoute(
  path: '/notes/:id',
  redirect: (context, state) => int.tryParse(state.pathParameters['id'] ?? '') == null ? '/not-found' : null,
  builder: ...,
);
```
`onException: (context, state, router) => router.go('/not-found')` handles unparseable/unknown links globally (verify behavior with `onEnter` in your version). `errorBuilder` renders a screen for unmatched locations.

## Transitions

```dart
GoRoute(
  path: '/photo/:id',
  pageBuilder: (context, state) => CustomTransitionPage(
    key: state.pageKey,
    child: PhotoScreen(id: state.pathParameters['id']!),
    transitionsBuilder: (context, anim, secondary, child) =>
        FadeTransition(opacity: CurvedAnimation(parent: anim, curve: Curves.easeOut), child: child),
  ),
);
```
Global default: `ThemeData.pageTransitionsTheme` (use `PredictiveBackPageTransitionsBuilder` on Android, `CupertinoPageTransitionsBuilder` on iOS). Respect `MediaQuery.disableAnimationsOf`.

## Observers and analytics

```dart
class ScreenObserver extends NavigatorObserver {
  @override void didPush(Route r, Route? p) => _log(r);
  @override void didPop(Route r, Route? p) => _log(p);
  void _log(Route? r) { final n = r?.settings.name; if (n != null) analytics.screen(n); }
}
```
Give routes `name:` so `settings.name` is populated; never log parameters containing PII (ids are fine, emails are not). Shell routes notify observers by default since 17.

## Web

Use path URL strategy: `usePathUrlStrategy()` from `flutter_web_plugins` before `runApp`. Server must rewrite unknown paths to `index.html`. Set `title` per route via `Title` widget.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| App resets to `/` on hot restart or state change | router recreated | provider-created once; `refreshListenable` not `ref.watch` |
| "Duplicate GlobalKey" in shell | reused `navigatorKey` across routers | one key per navigator |
| Back exits app from detail | used `go` into sub-route without parent | route nesting under parent `GoRoute` |
| Blank screen after `go` | path typo/no match | `debugLogDiagnostics`, `errorBuilder` |
| `state.extra` null | refresh/deep link | pass id; load in screen |
| Redirect loop exception | guard A→B, guard B→A | single central redirect with explicit allow-list |
| Query param with `+`/space wrong | manual string concat | build with `Uri` |

## Checklist

- [ ] Router created once, disposed with provider
- [ ] All routes named or typed; no raw strings in widgets
- [ ] Not-found and malformed-id handled
- [ ] Analytics via observer, no PII
- [ ] Route table has widget tests for redirects
