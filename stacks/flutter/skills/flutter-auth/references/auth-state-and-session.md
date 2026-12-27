# Auth state, session restore and router integration

Read when: implementing or fixing login/logout, boot-time session restore, guards, session expiry, account switching.
Targets: Riverpod 3.x, go_router 18.x, dio 5.x, flutter_secure_storage. Token refresh mechanics are in the networking skill.

## Model

```dart
sealed class AuthState { const AuthState(); }
final class AuthUnknown extends AuthState { const AuthUnknown(); }
final class Unauthenticated extends AuthState { const Unauthenticated({this.reason}); final SignOutReason? reason; }
final class Authenticated extends AuthState { const Authenticated(this.user, {this.needsOnboarding = false}); final User user; final bool needsOnboarding; }
enum SignOutReason { userAction, sessionExpired, accountDeleted, revoked }
```
Repository contract:
```dart
abstract interface class AuthRepository {
  Future<User?> restore();                              // validates stored session; null → signed out
  Future<User> signIn(String email, String password);
  Future<User> signUp(SignUp data);
  Future<User> signInWithProvider(ProviderCredential c);
  Future<void> signOut();                               // best-effort server revoke
  Future<void> deleteAccount();
  Stream<SessionEvent> get sessionEvents;               // expired/revoked from interceptor
}
```

## Notifier

```dart
@Riverpod(keepAlive: true)
class Auth extends _$Auth {
  @override
  AuthState build() {
    final sub = ref.watch(authRepositoryProvider).sessionEvents.listen((e) {
      if (e == SessionEvent.expired) _clear(SignOutReason.sessionExpired);
    });
    ref.onDispose(sub.cancel);
    _restore();
    return const AuthUnknown();
  }

  Future<void> _restore() async {
    try {
      final user = await ref.read(authRepositoryProvider).restore();
      if (!ref.mounted) return;
      state = user == null ? const Unauthenticated() : Authenticated(user);
    } on NetworkFailure {
      // offline start: trust cached user if token exists; verify on first request
      final cached = await ref.read(authRepositoryProvider).cachedUser();
      if (!ref.mounted) return;
      state = cached == null ? const Unauthenticated() : Authenticated(cached);
    } catch (_) {
      if (ref.mounted) state = const Unauthenticated();
    }
  }

  Future<void> signIn(String email, String password) async {
    final user = await ref.read(authRepositoryProvider).signIn(email, password);   // throws Failure; UI handles via its own AsyncValue
    if (ref.mounted) state = Authenticated(user);
  }

  Future<void> signOut() async {
    await ref.read(sessionCleanerProvider).clean(reason: SignOutReason.userAction);   // revoke, push unregister, purge
    if (ref.mounted) state = const Unauthenticated(reason: SignOutReason.userAction);
  }
  Future<void> _clear(SignOutReason r) async { await ref.read(sessionCleanerProvider).clean(reason: r); if (ref.mounted) state = Unauthenticated(reason: r); }
}
```
Do not catch failures inside `signIn`; let the form's submit notifier show them. The `AuthUnknown` state exists only at boot.

## Router integration

Feed `refreshListenable` from this provider (see routing skill) and keep the redirect function pure: `AuthUnknown` → splash; `Unauthenticated` on private path → `/login?from=`; `Authenticated` on `/login` → `from` or `/`. On `Unauthenticated(reason: sessionExpired)` show a one-time "Session expired" message on the login screen.

## Scoping user data

| Approach | When |
|---|---|
| Providers `ref.watch(authProvider)` and derive from `user.id` | simple; auto-resets when user changes |
| `ProviderScope(key: ValueKey(userId))` below auth gate | hard reset of all user-scoped providers on login/logout |
| Separate DB per user | strongest isolation |
Do not keep user-scoped data in `keepAlive` providers that do not depend on the user.

## Session cleaner

```dart
class SessionCleaner {
  Future<void> clean({required SignOutReason reason}) async {
    _sync.stop();                                              // sync worker
    if (reason == SignOutReason.userAction) { try { await _api.logout().timeout(const Duration(seconds: 3)); } catch (_) {} }
    await _push.unregisterDevice().catchError((_) {});
    await _tokens.clear();
    await _db.purgeUser(_userId);
    await _settings.removeUserKeys(_userId);
    await _files.clearPrivate();
    await _analytics.reset();
  }
}
```
Idempotent: calling twice is safe. If purge fails midway, mark `needs_purge` flag and retry at next launch before showing any user data.

## Multi-account (optional)

Store sessions keyed by user id; `activeUserId` in prefs; switching = change active id + recreate scope. Separate DB files and token entries per account; show account chooser; limit count.

## Login screen behaviour

Disable button while pending, show field errors from 422 and a generic banner for 401 (`invalidCredentials`), rate-limit message from 429 with Retry-After, offline message; autofill hints; password visibility toggle; "forgot password"; keep email value after failure; clear password. After success: `TextInput.finishAutofillContext()`, navigate via router redirect (state change) rather than manual `go`, except to honor `from`.

## Session expiry UX

On refresh failure: if the user is mid-edit, persist draft (preferences/DB) → login (`from=current`) → return and restore. Background sync stops; pending outbox entries remain tied to the user and resume after the same user logs in (different user: warn and quarantine).

## Backend mapping

| Backend | Session facts |
|---|---|
| Laravel Sanctum token | `POST /login` returns plain token; send as Bearer; revoke via `DELETE /logout` (current token); no refresh by default; configure expiration; use device name abilities |
| Laravel Passport / OAuth2 | access + refresh tokens, `/oauth/token`, scopes; use refresh flow |
| Serverpod | auth module session keys managed by the Flutter session manager; call module sign-out; endpoints annotated `requireLogin` (verify names in current version) |
Always validate session on boot with a cheap authenticated call (`GET /me`) unless offline.

## Testing

```dart
test('restore with expired refresh → Unauthenticated', () async {
  final c = ProviderContainer.test(overrides: [authRepositoryProvider.overrideWithValue(FakeAuthRepo(restore: () async => null))]);
  expect(c.read(authProvider), isA<AuthUnknown>());
  await c.read(authProvider.notifier).future;      // if exposing a future; else pump listener
  expect(c.read(authProvider), isA<Unauthenticated>());
});
```
Cases: boot signed-in online/offline, boot with invalid token, sign-in success/failure, signOut clears DB and prefs, session-expired event, switching account shows no stale data, router redirect table.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Login flash on launch | initial state `Unauthenticated` | `AuthUnknown` + splash |
| User B sees user A data | `keepAlive` providers not scoped | scope or invalidate |
| Signed out when offline | restore treats network error as invalid | trust local until online verification |
| Logout hangs | awaiting server on poor network | timeout, best effort |
| Router resets on auth change | router rebuilt via `watch` | `refreshListenable` |
| Back button returns to private screen after logout | stack not cleared | `go('/login')`/redirect replaces stack |

## Checklist

- [ ] Sealed auth state with boot `Unknown`
- [ ] Single cleaner for logout/expiry/delete, idempotent
- [ ] User-scoped providers/DB/prefs isolated and purged
- [ ] Redirect logic unit-tested; deep link `from` validated
- [ ] Offline start and expiry mid-edit handled
