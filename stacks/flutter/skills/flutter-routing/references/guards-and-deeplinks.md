# Route guards, deep links and universal links

Read when: adding auth/onboarding redirects, configuring Android App Links / iOS Universal Links / custom schemes, handling push-to-route, testing links, reviewing link security.
Targets: go_router 18.x, Flutter 3.50 (deep linking enabled by default), Android 17, iOS 27 (verify store/OS specifics).

## Central redirect

```dart
String? authRedirect(AuthState auth, GoRouterState state) {
  final loc = state.matchedLocation;
  const publicPaths = {'/login', '/register', '/forgot', '/splash', '/terms'};
  final isPublic = publicPaths.contains(loc);

  return switch (auth) {
    AuthUnknown() => loc == '/splash' ? null : '/splash?from=${Uri.encodeComponent(state.uri.toString())}',
    Unauthenticated() when !isPublic => '/login?from=${Uri.encodeComponent(state.uri.toString())}',
    Authenticated() when loc == '/login' || loc == '/splash' => _safeFrom(state) ?? '/',
    Authenticated(needsOnboarding: true) when loc != '/onboarding' => '/onboarding',
    _ => null,
  };
}

String? _safeFrom(GoRouterState s) {
  final from = s.uri.queryParameters['from'];
  if (from == null || !from.startsWith('/') || from.startsWith('//')) return null;   // in-app only
  return from;
}
```
Order of checks: loading → unauthenticated → authenticated-on-public → onboarding/permissions → role.

## Guard types

| Guard | Where | Note |
|---|---|---|
| Auth | top-level `redirect` | driven by `refreshListenable` |
| Role/entitlement | route-level `redirect` | server still enforces |
| Onboarding/consent | top-level, after auth | store completion in secure prefs + server |
| Unsaved changes | `PopScope(canPop: !dirty, onPopInvokedWithResult: ...)` | not a router redirect |
| Feature flag | route `redirect` to `/not-available` | fetch flags before router starts |
| Intercept link before routing | `onEnter` (verify signature in installed version) | allow/block, run side effects like logging a referral |

Client guards are UX only. The backend (Laravel policies, Serverpod endpoint auth) must authorize every request.

## Android App Links

1. `AndroidManifest.xml` activity:
```xml
<intent-filter android:autoVerify="true">
  <action android:name="android.intent.action.VIEW"/>
  <category android:name="android.intent.category.DEFAULT"/>
  <category android:name="android.intent.category.BROWSABLE"/>
  <data android:scheme="https" android:host="example.com" android:pathPrefix="/n"/>
</intent-filter>
```
2. Host `https://example.com/.well-known/assetlinks.json` (no redirects, `application/json`) with package name and the SHA-256 of the signing cert(s). Include Play App Signing cert (from Play Console) as well as upload/debug certs for testing.
3. Check: `adb shell pm get-app-links com.example.app`; reset: `adb shell pm verify-app-links --re-verify com.example.app`.
4. Custom scheme (`myapp://`) only as a fallback; any app can claim it.

## iOS Universal Links

1. Xcode → Signing & Capabilities → Associated Domains: `applinks:example.com`.
2. Host `https://example.com/.well-known/apple-app-site-association` (no extension, `application/json`, no redirect):
```json
{"applinks":{"details":[{"appIDs":["TEAMID.com.example.app"],"components":[{"/":"/n/*"}]}]}}
```
3. Test on a device (simulator caching is flaky): `xcrun simctl openurl booted https://example.com/n/42`.
4. Universal links need a user gesture from outside the domain (typing the URL in Safari does not open the app).

## Flutter side

Default handling passes the link path to go_router, so `/n/42` must match a route. If paths differ from route paths, rewrite in `redirect`/`onEnter`:
```dart
if (state.uri.path.startsWith('/n/')) return '/notes/${state.pathParameters['id'] ?? state.uri.pathSegments.last}';
```
Disable framework deep-link handling only when using a plugin (`app_links`) that owns it: Android `<meta-data android:name="flutter_deeplinking_enabled" android:value="false"/>`, iOS `FlutterDeepLinkingEnabled` = NO in Info.plist (verify key names in current docs).

Cold start vs warm: both go through the router; test both (`adb shell am start` while app killed vs foreground).

## Link to push notification routes

Put a `route` (path) in the notification data payload, not a screen name. On tap: `router.go(path)` after validating it with the same allow-list logic. Details in the push skill.

## Deferred deep links (install attribution)

Require a service (Branch, AppsFlyer, Play Install Referrer): parse once after first launch, route, clear. Treat payload as untrusted.

## Security

- Allow-list schemes and hosts; ignore unknown. Never `launchUrl` or `go` to arbitrary `from`/`redirect` values (open redirect).
- Links must not carry tokens, OTPs or PII; use short-lived one-time codes exchanged with the backend.
- A link that triggers a state change (verify email, accept invite) must show a confirmation screen and require authentication when relevant.
- Handle links arriving while locked/logged out: stash `from`, finish login, then route.

## Testing

```dart
testWidgets('unauthenticated deep link goes to login with from', (tester) async {
  final c = ProviderContainer.test(overrides: [authProvider.overrideWith(() => FakeAuth(Unauthenticated()))]);
  final router = c.read(routerProvider);
  await tester.pumpWidget(UncontrolledProviderScope(container: c, child: MaterialApp.router(routerConfig: router)));
  router.go('/notes/42');
  await tester.pumpAndSettle();
  expect(router.state.uri.path, '/login');
  expect(router.state.uri.queryParameters['from'], '/notes/42');
});
```
Add cases: authenticated on `/login`, loading state, malformed id, onboarding incomplete.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| App Link opens browser | verification failed (cert mismatch, redirect, wrong host) | `pm get-app-links`, add Play signing SHA-256 |
| Universal link opens Safari | AASA cached/not served correctly or tapped on same domain | validate JSON, use device, long-press → Open |
| Login flash on cold start | redirect treats loading as unauthenticated | `AuthUnknown` → splash |
| Infinite redirect | `/login` guarded for authenticated and unauthenticated both | explicit public set |
| Link lost after login | `from` not preserved | encode and restore |
| Works debug, fails release | debug cert fingerprint only | add release/Play signing cert |

## Checklist

- [ ] Single redirect function, unit-tested for each auth state
- [ ] `from` restricted to in-app paths
- [ ] assetlinks/AASA hosted and verified on real devices
- [ ] Cold and warm start links tested
- [ ] No sensitive data in URLs; state changes confirmed in UI
